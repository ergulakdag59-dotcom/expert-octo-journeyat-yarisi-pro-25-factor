"""CSV ingestion and normalization for Turkish race-card exports.

This module deliberately does not invent factor values. Official card fields are
normalized as race/horse metadata; only explicit numeric factor columns are scored.
"""
from __future__ import annotations
import csv
import io
import re
from typing import Any

ALIASES = {
    "race_date": ["race_date", "tarih", "koşu tarihi", "kosu tarihi"],
    "venue": ["venue", "hipodrom", "şehir", "sehir", "pist yeri", "racecourse"],
    "race_number": ["race_number", "koşu no", "kosu no", "koşu", "kosu"],
    "race_name": ["race_name", "koşu adı", "kosu adi"],
    "horse_name": ["name", "horse_name", "at adı", "at adi", "at"],
    "race_date": ["country_date"],
    "horse_number": ["horse_number", "at no", "no", "numara"],
    "age": ["age", "yaş", "yas"],
    "sex": ["sex", "cinsiyet"],
    "weight": ["weight", "kilo", "sıklet", "siklet", "carried_weight", "weight_kg"],
    "jockey": ["jockey", "jokey"],
    "trainer": ["trainer", "antrenör", "antrenor"],
    "owner": ["owner", "sahip"],
    "draw": ["draw", "kulvar", "start", "çıkış kulvarı", "cikis kulvari", "draw_position", "actual_gate"],
    "distance": ["distance", "mesafe", "distance_m"],
    "surface": ["surface", "pist"],
    "breed": ["breed", "ırk", "irk"],
    "breed": ["breed", "ırk", "irk"],
    "odds": ["odds", "ganyan", "oran"],
}

def _norm(value: Any) -> str:
    value = str(value or "").strip().casefold()
    value = value.translate(str.maketrans({"ı":"i","İ":"i","ş":"s","ğ":"g","ü":"u","ö":"o","ç":"c"}))
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")

_LOOKUP = {_norm(alias): key for key, aliases in ALIASES.items() for alias in aliases}\n\n# Legacy scoring-template headers -> canonical 25-factor model keys.
# Multiple source columns for one factor are averaged, never silently overwritten.
FACTOR_ALIASES = {
    "recent_form": ["last_six_form"],
    "consistency": ["last_three_trend", "training_consistency"],
    "reliability": ["win_place_rate"],
    "class_level": ["class_competition"],
    "days_since_run": ["fitness_rest_days"],
    "pedigree_origin": ["sire_surface_fit", "dam_family_fit"],
    "distance_fit": ["distance_pedigree_fit"],
    "surface_fit": ["surface_distance_aptitude"],
    "weight_advantage": ["carried_weight"],
    "field_strength": ["handicap_rating"],
    "draw_bias_fit": ["draw_position"],
    "gate_position": ["draw_position"],
    "age_profile": ["age_development"],
    "jockey_form": ["jockey_win_rate"],
    "trainer_form": ["trainer_current_form"],
    "course_experience": ["trainer_course_record"],
    "workout_form": ["latest_workout"],
    "fitness": ["workout_progress"],
    "early_speed": ["early_speed_pressure"],
    "sprint_finish": ["sprint_finish", "last_400m_performance"],
    "pace_suitability": ["pace_suitability"],
    "running_style_match": ["traffic_positioning"],
}
_FACTOR_LOOKUP = {_norm(alias): key for key, aliases in FACTOR_ALIASES.items() for alias in aliases}


def parse_turkish_number(value: Any) -> float | None:
    if value is None: return None
    raw = str(value).strip().replace(" ", "")
    if not raw: return None
    # Turkish decimal comma; tolerate thousands separators.
    if "," in raw and "." in raw: raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw: raw = raw.replace(",", ".")
    try: return float(raw)
    except ValueError: return None

def read_race_csv(raw: bytes, factor_weights: dict[str, int]) -> dict[str, Any]:
    text = None
    for encoding in ("utf-8-sig", "cp1254", "latin-1"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None: raise ValueError("CSV kodlaması okunamadı.")
    sample = text[:4096]
    try: dialect = csv.Sniffer().sniff(sample, delimiters=",;\\t")
    except csv.Error: dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    if not reader.fieldnames: return {"races": [], "row_count": 0}
    rows = []
    for source in reader:
        row = {_norm(k): v for k, v in source.items() if k is not None}
        meta: dict[str, Any] = {}
        for source_key, value in row.items():
            canonical = _LOOKUP.get(source_key)
            if canonical and value not in (None, ""): meta[canonical] = value.strip()
        horse_name = meta.get("horse_name")
        if not horse_name: continue
        factor_values: dict[str, list[float]] = {}
        for source_key, raw_value in row.items():
            factor_key = _FACTOR_LOOKUP.get(source_key)
            if factor_key is None and source_key in factor_weights:
                factor_key = source_key
            if factor_key in factor_weights:
                value = parse_turkish_number(raw_value)
                if value is not None:
                    factor_values.setdefault(factor_key, []).append(value)
        factors = {key: sum(values) / len(values) for key, values in factor_values.items()}
        meta["name"] = horse_name
        meta["factors"] = factors
        meta["horse_number"] = meta.get("horse_number")
        rows.append(meta)
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for horse in rows:
        key = (str(horse.get("race_date", "")), str(horse.get("venue", "")), str(horse.get("race_number", "")))
        groups.setdefault(key, []).append(horse)
    races = []
    for (race_date, venue, race_number), horses in groups.items():
        races.append({
            "race_date": race_date or None, "venue": venue or None,
            "race_number": race_number or None,
            "race_name": next((h.get("race_name") for h in horses if h.get("race_name")), None),
            "distance": next((h.get("distance") for h in horses if h.get("distance")), None),
            "surface": next((h.get("surface") for h in horses if h.get("surface")), None),
            "horses": horses,
        })
    return {"races": races, "row_count": len(rows), "race_count": len(races)}
