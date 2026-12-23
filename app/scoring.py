"""Transparent 25-factor scoring engine. Missing inputs are neutral and reduce confidence."""
from typing import Any
from .agf_memory import analyze_agf_history\nfrom .performance_profile import analyze_performance_profile

FACTOR_WEIGHTS = {
    "recent_form":7,"class_level":4,"distance_fit":6,"surface_fit":6,"pedigree_origin":5,
    "workout_form":4,"weight_advantage":4,"draw_bias_fit":4,"jockey_form":4,"trainer_form":4,
    "early_speed":4,"sprint_finish":4,"pace_suitability":4,"course_experience":4,
    "distance_experience":4,"consistency":4,"fitness":4,"age_profile":3,
    "sex_race_suitability":2,"field_strength":3,"class_transition":3,"days_since_run":2,
    "gate_position":3,"running_style_match":4,"reliability":4
}
assert sum(FACTOR_WEIGHTS.values()) == 100

def score_horse(factors: dict[str, Any] | None) -> dict[str, Any]:
    factors = factors or {}
    total, missing, breakdown = 0.0, [], {}
    for name, weight in FACTOR_WEIGHTS.items():
        raw = factors.get(name)
        try:
            value = 50.0 if raw is None or raw == "" else max(0.0, min(100.0, float(raw)))
            if raw is None or raw == "": missing.append(name)
        except (TypeError, ValueError):
            value = 50.0
            missing.append(name)
        contribution = value * weight / 100
        total += contribution
        breakdown[name] = {"score": round(value,2), "weight":weight, "contribution":round(contribution,2)}
    return {"score":round(total,2),"factor_count":25,"provided_factor_count":25-len(missing),
            "missing_factors":missing,"confidence":round((25-len(missing))/25*100,1),"breakdown":breakdown}


def analyze_hidden_favorite(signals: dict[str, Any] | None) -> dict[str, Any]:
    """Heuristic radar from supplied signals; never changes the 25-factor score."""
    signals = signals or {}
    values: list[float] = []
    used: list[str] = []
    recent = signals.get("recent_finishes")
    if isinstance(recent, list):
        positions = []
        for item in recent[:5]:
            try:
                pos = float(item)
                if pos > 0:
                    positions.append(pos)
            except (TypeError, ValueError):
                continue
        if positions:
            values.append(sum(max(0.0, 100.0 - (p - 1.0) * 15.0) for p in positions) / len(positions))
            used.append("recent_finishes")
    for key in ("workout_score", "jockey_form_score", "weight_advantage_score", "track_distance_fit_score"):
        raw = signals.get(key)
        try:
            if raw is not None and raw != "":
                values.append(max(0.0, min(100.0, float(raw))))
                used.append(key)
        except (TypeError, ValueError):
            pass
    if not values:
        return {"status": "veri_yok", "radar_score": None, "signal_count": 0, "signals_used": [],
                "note": "Gizli favori göstergeleri için veri sağlanmadı."}
    score = round(sum(values) / len(values), 1)
    status = "guclu_sinyal" if len(values) >= 2 and score >= 70 else ("izlemeye_deger" if score >= 60 else "belirgin_sinyal_yok")
    return {"status": status, "radar_score": score, "signal_count": len(values), "signals_used": used,
            "note": "Kural tabanlı yardımcı göstergedir; 25 faktör puanını veya sıralamasını değiştirmez."}

def rank_horses(horses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [{**h, **score_horse(h.get("factors")), **({"historical_agf": analyze_agf_history(h.get("agf_history"))} if "agf_history" in h else {}), **({"hidden_favorite_radar": analyze_hidden_favorite(h.get("hidden_favorite_signals"))} if "hidden_favorite_signals" in h else {}), **({"performance_profile": analyze_performance_profile(h.get("performance_history", []), h.get("target_race"))} if "performance_history" in h else {})} for h in horses]
    ranked.sort(key=lambda h:h["score"], reverse=True)
    for i,h in enumerate(ranked,1): h["rank"]=i
    return ranked
