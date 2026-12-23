"""Optional PostgreSQL persistence for imported historical race results."""
from __future__ import annotations
import hashlib
import json
import os
from typing import Any

DDL = """
CREATE TABLE IF NOT EXISTS historical_race_results (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_row_hash CHAR(64) NOT NULL UNIQUE,
    race_date TEXT,
    venue TEXT,
    race_number TEXT,
    horse_name TEXT NOT NULL,
    horse_number TEXT,
    jockey TEXT,
    trainer TEXT,
    finish_position INTEGER NOT NULL,
    distance INTEGER,
    surface TEXT,
    race_group TEXT,
    field_size INTEGER,
    odds TEXT,
    finish_time TEXT,
    raw_result JSONB NOT NULL,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_hrr_horse_date
    ON historical_race_results (horse_name, race_date);
CREATE INDEX IF NOT EXISTS idx_hrr_track_distance
    ON historical_race_results (venue, surface, distance);
"""

def database_url() -> str | None:
    return os.getenv("DATABASE_URL") or None

def persist_results(results: list[dict[str, Any]], source: str = "UA Racing CSV export") -> dict[str, int]:
    url = database_url()
    if not url:
        return {"inserted": 0, "duplicates": 0, "persisted": 0}
    try:
        import psycopg
        from psycopg.types.json import Jsonb
    except ImportError as exc:
        raise RuntimeError("PostgreSQL sürücüsü kurulu değil.") from exc

    inserted = duplicates = 0
    with psycopg.connect(url) as conn:
        conn.execute(DDL)
        for row in results:
            canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            row_hash = hashlib.sha256((source + "|" + canonical).encode("utf-8")).hexdigest()
            cur = conn.execute(
                """INSERT INTO historical_race_results
                (source, source_row_hash, race_date, venue, race_number, horse_name,
                 horse_number, jockey, trainer, finish_position, distance, surface,
                 race_group, field_size, odds, finish_time, raw_result)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (source_row_hash) DO NOTHING""",
                (source, row_hash, row.get("race_date"), row.get("venue"),
                 row.get("race_number"), row["horse_name"], row.get("horse_number"),
                 row.get("jockey"), row.get("trainer"), row["finish_position"],
                 row.get("distance"), row.get("surface"), row.get("group"),
                 row.get("field_size"), row.get("odds"), row.get("time"), Jsonb(row)),
            )
            if cur.rowcount:
                inserted += 1
            else:
                duplicates += 1
    return {"inserted": inserted, "duplicates": duplicates, "persisted": inserted}
