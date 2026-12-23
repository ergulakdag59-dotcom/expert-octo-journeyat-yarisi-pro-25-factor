"""Import adapter for UA Racing historical result CSV exports.

The public results page is JavaScript-driven; this adapter intentionally accepts
an exported CSV rather than assuming an undocumented/private API endpoint.
"""
from __future__ import annotations
import csv
import io
import re
from typing import Any

ALIASES = {
    "race_date": ("race_date", "date", "tarih", "kosu_tarihi", "koşu_tarihi"),
    "venue": ("venue", "hipodrom", "racecourse", "course", "sehir", "şehir"),
    "race_number": ("race_number", "kosu_no", "koşu_no", "race_no"),
    "horse_name": ("horse_name", "horse", "at", "at_adi", "at_adı", "name"),
    "horse_number": ("horse_number", "at_no", "numara", "no"),
    "jockey": ("jockey", "jokey", "jockey_name"),
    "trainer": ("trainer", "antrenor", "antrenör", "trainer_name"),
    "finish_position": ("finish_position", "position", "place", "sira", "sıra", "bitiris", "bitiş"),
    "distance": ("distance", "mesafe", "distance_m"),
    "surface": ("surface", "pist", "track_surface"),
    "group": ("group", "race_class", "class", "kosu_grubu", "koşu_grubu", "sart", "şart"),
    "field_size": ("field_size", "starters", "runner_count", "katilimci", "katılımcı"),
    "odds": ("odds", "ganyan", "final_odds"),
    "time": ("time", " derece", "derece", "finish_time"),
}

def _norm(value: Any) -> str:
    value = str(value or "").strip().casefold()
    value = value.translate(str.maketrans({"ı":"i","ş":"s","ğ":"g","ü":"u","ö":"o","ç":"c"}))
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")

LOOKUP = {_norm(alias): key for key, aliases in ALIASES.items() for alias in aliases}

def parse_uat_results_csv(raw: bytes) -> dict[str, Any]:
    decoded = None
    for encoding in ("utf-8-sig", "cp1254", "latin-1"):
        try:
            decoded = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if decoded is None:
        raise ValueError("CSV kodlaması okunamadı.")
    try:
        dialect = csv.Sniffer().sniff(decoded[:4096], delimiters=",;\\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(decoded), dialect=dialect)
    if not reader.fieldnames:
        raise ValueError("CSV başlık satırı bulunamadı.")
    rows = []
    for source in reader:
        row = {LOOKUP.get(_norm(k), _norm(k)): (v.strip() if isinstance(v, str) else v)
               for k, v in source.items() if k is not None}
        if not row.get("horse_name"):
            continue
        if not row.get("finish_position"):
            continue
        try:
            position = int(float(str(row["finish_position"]).replace(",", ".")))
            if position <= 0:
                continue
        except (TypeError, ValueError):
            continue
        try:
            distance = int(float(str(row.get("distance") or "").replace(",", ".")))
        except (TypeError, ValueError):
            distance = None
        try:
            field_size = int(float(str(row.get("field_size") or "").replace(",", ".")))
        except (TypeError, ValueError):
            field_size = None
        rows.append({
            "race_date": row.get("race_date") or None,
            "venue": row.get("venue") or None,
            "race_number": row.get("race_number") or None,
            "horse_name": row["horse_name"],
            "horse_number": row.get("horse_number") or None,
            "jockey": row.get("jockey") or None,
            "trainer": row.get("trainer") or None,
            "finish_position": position,
            "distance": distance,
            "surface": row.get("surface") or None,
            "group": row.get("group") or None,
            "field_size": field_size,
            "odds": row.get("odds") or None,
            "time": row.get("time") or None,
        })
    if not rows:
        raise ValueError("CSV içinde at adı ve geçerli bitiriş sırası bulunan sonuç satırı bulunamadı.")
    return {"source": "UA Racing CSV export", "row_count": len(rows), "results": rows}
