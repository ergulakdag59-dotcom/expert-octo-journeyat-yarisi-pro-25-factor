"""Transparent 25-factor scoring engine. Missing inputs are neutral and reduce confidence."""
from typing import Any
from .agf_memory import analyze_agf_history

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

def rank_horses(horses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [{**h, **score_horse(h.get("factors")), **({"historical_agf": analyze_agf_history(h.get("agf_history"))} if "agf_history" in h else {})} for h in horses]
    ranked.sort(key=lambda h:h["score"], reverse=True)
    for i,h in enumerate(ranked,1): h["rank"]=i
    return ranked
