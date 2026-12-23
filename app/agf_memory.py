"""Historical AGF memory: descriptive signals from explicitly supplied past-race data."""
from typing import Any


def analyze_agf_history(history: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarize historical AGF favorite outcomes without inventing missing records.

    Each item may contain agf_rank (1 means favorite), agf_percent, and
    finish_position (1 means winner). Missing fields are excluded from the
    corresponding metric rather than imputed.
    """
    rows = history or []
    valid = [r for r in rows if isinstance(r, dict)]
    favorite_rows = [r for r in valid if r.get("agf_rank") == 1]
    favorite_outcomes = [
        r for r in favorite_rows
        if isinstance(r.get("finish_position"), (int, float))
    ]
    favorite_wins = sum(1 for r in favorite_outcomes if r["finish_position"] == 1)
    failed_favorites = sum(1 for r in favorite_outcomes if r["finish_position"] != 1)
    low_agf_wins = sum(
        1 for r in valid
        if isinstance(r.get("agf_percent"), (int, float))
        and 0 <= r["agf_percent"] <= 5
        and r.get("finish_position") == 1
    )
    known_agf = [
        float(r["agf_percent"]) for r in valid
        if isinstance(r.get("agf_percent"), (int, float))
        and 0 <= r["agf_percent"] <= 100
    ]
    win_rate = (
        round(favorite_wins / len(favorite_outcomes) * 100, 1)
        if favorite_outcomes else None
    )
    if len(favorite_outcomes) == 0 and low_agf_wins == 0:
        signal = "yetersiz_veri"
    elif low_agf_wins:
        signal = "dusuk_agf_ile_kazanmis"
    elif failed_favorites >= 2 and favorite_wins == 0:
        signal = "gecmis_favori_basarisizligi"
    elif favorite_wins:
        signal = "gecmis_favori_kazanmis"
    else:
        signal = "sinirli_veri"

    return {
        "history_race_count": len(valid),
        "favorite_race_count": len(favorite_outcomes),
        "favorite_wins": favorite_wins,
        "favorite_failed_to_win": failed_favorites,
        "favorite_win_rate_percent": win_rate,
        "low_agf_wins_le_5_percent": low_agf_wins,
        "average_historical_agf_percent": round(sum(known_agf) / len(known_agf), 2) if known_agf else None,
        "signal": signal,
        "data_note": "Yalnizca gonderilen gecmis AGF ve bitiris kayitlari kullanildi; eksik veri tahmin edilmedi."
    }
