"""Historical horse performance profiles by surface, distance and race class."""
from __future__ import annotations
from collections import defaultdict
from typing import Any

def _key(value: Any) -> str:
    return " ".join(str(value or "Bilinmiyor").strip().casefold().split())

def _result_stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    valid = []
    for row in rows:
        try:
            pos = int(float(row.get("finish_position")))
            if pos > 0: valid.append((pos, int(float(row.get("field_size") or 0))))
        except (TypeError, ValueError):
            continue
    if not valid:
        return {"starts": 0, "wins": 0, "places": 0, "win_rate_pct": None, "place_rate_pct": None, "avg_finish": None}
    starts = len(valid)
    wins = sum(1 for pos, _ in valid if pos == 1)
    places = sum(1 for pos, _ in valid if pos <= 3)
    return {"starts": starts, "wins": wins, "places": places,
            "win_rate_pct": round(wins / starts * 100, 1),
            "place_rate_pct": round(places / starts * 100, 1),
            "avg_finish": round(sum(pos for pos, _ in valid) / starts, 2)}

def analyze_performance_profile(history: list[dict[str, Any]], target: dict[str, Any] | None = None) -> dict[str, Any]:
    if not history:
        return {"status": "yetersiz_veri", "total_starts": 0, "surface": {}, "distance_bands": {}, "groups": {},
                "target_match": None, "note": "Atın geçmiş yarış sonuçları sağlanmadı."}
    surfaces: dict[str, list] = defaultdict(list)
    distances: dict[str, list] = defaultdict(list)
    groups: dict[str, list] = defaultdict(list)
    valid_history = []
    for row in history:
        if not isinstance(row, dict): continue
        try: distance = int(float(row.get("distance")))
        except (TypeError, ValueError): distance = 0
        surfaces[_key(row.get("surface"))].append(row)
        groups[_key(row.get("group") or row.get("race_class"))].append(row)
        if distance:
            band = ("1000-1200" if distance <= 1200 else "1300-1400" if distance <= 1400 else
                    "1500-1600" if distance <= 1600 else "1700-2000" if distance <= 2000 else "2100+")
            distances[band].append(row)
        valid_history.append(row)
    summarize = lambda mapping: {k: _result_stats(v) for k, v in sorted(mapping.items())}
    match = None
    if target:
        requested = {"surface": target.get("surface"), "distance": target.get("distance"), "group": target.get("group") or target.get("race_class")}
        selected = [r for r in valid_history
                    if (not requested["surface"] or _key(r.get("surface")) == _key(requested["surface"]))
                    and (not requested["distance"] or str(r.get("distance")) == str(requested["distance"]))
                    and (not requested["group"] or _key(r.get("group") or r.get("race_class")) == _key(requested["group"]))]
        match = {"criteria": requested, **_result_stats(selected),
                 "status": "veri_var" if _result_stats(selected)["starts"] else "eslesen_gecmis_yaris_yok"}
    return {"status": "analiz_edildi", "total_starts": sum(_result_stats([r])["starts"] for r in valid_history),
            "surface": summarize(surfaces), "distance_bands": summarize(distances), "groups": summarize(groups),
            "target_match": match,
            "note": "Başarı oranları yalnızca sağlanan geçmiş yarış sonuçlarından hesaplanır; tabela ilk üç olarak tanımlanmıştır."}
