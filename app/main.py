from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel, Field
from .scoring import rank_horses, score_horse, FACTOR_WEIGHTS
from .ingestion import read_race_csv
from .agf_memory import analyze_agf_history
from .performance_profile import analyze_performance_profile
from .uat_results import parse_uat_results_csv
from .historical_store import database_url, persist_results

app = FastAPI(title="AT YARIŞI PRO 25 FACTOR", version="0.4.0")

class AgfHistoryRequest(BaseModel):
    history: list[dict] = Field(default_factory=list)

class Horse(BaseModel):
    name: str
    horse_number: str | None = None
    factors: dict[str, float] = Field(default_factory=dict)
    agf_history: list[dict] = Field(default_factory=list)
    hidden_favorite_signals: dict = Field(default_factory=dict)
    performance_history: list[dict] = Field(default_factory=list)
    target_race: dict = Field(default_factory=dict)

@app.get("/health")
def health():
    return {"status": "ok", "service": "AT YARIŞI PRO 25 FACTOR", "version": app.version}

@app.get("/factors")
def factors():
    return {"count": len(FACTOR_WEIGHTS), "weights": FACTOR_WEIGHTS, "weight_total": sum(FACTOR_WEIGHTS.values())}

@app.post("/performance-profile")
def performance_profile(request: AgfHistoryRequest):
    return analyze_performance_profile(request.history)

@app.post("/agf-memory")
def agf_memory(request: AgfHistoryRequest):
    return analyze_agf_history(request.history)

@app.post("/score")
def score(horse: Horse):
    return {"name": horse.name, **score_horse(horse.factors)}

@app.post("/rank")
def rank(horses: list[Horse]):
    return rank_horses([h.model_dump() for h in horses])

@app.post("/import/csv")
async def import_csv(file: UploadFile):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Yalnızca CSV dosyası kabul edilir.")
    try:
        parsed = read_race_csv(await file.read(), FACTOR_WEIGHTS)
        for race in parsed["races"]:
            race["horses"] = rank_horses(race["horses"])
        return parsed
    except ValueError as exc:
        raise HTTPException(400, str(exc))

@app.post("/import/uat-results")
async def import_uat_results(file: UploadFile):
    """Parse UA Racing CSV exports, profile horses, and persist idempotently when configured."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Yalnızca CSV dosyası kabul edilir.")
    try:
        parsed = parse_uat_results_csv(await file.read())
        grouped: dict[str, list[dict]] = {}
        for result in parsed["results"]:
            grouped.setdefault(result["horse_name"], []).append({
                "finish_position": result["finish_position"],
                "distance": result["distance"],
                "surface": result["surface"],
                "group": result["group"],
                "field_size": result["field_size"],
            })
        parsed["horse_profiles"] = {
            name: analyze_performance_profile(history)
            for name, history in sorted(grouped.items())
        }
        parsed["horse_count"] = len(grouped)
        if database_url():
            try:
                parsed["storage"] = "postgresql"
                parsed["persistence"] = persist_results(parsed["results"])
            except Exception as exc:
                raise HTTPException(503, f"Veritabanına kayıt başarısız: {type(exc).__name__}") from exc
            parsed["note"] = "CSV doğrulandı, at profilleri hesaplandı ve yeni kayıtlar PostgreSQL'e eklendi. Tekrarlanan satırlar hash ile atlandı."
        else:
            parsed["storage"] = "preview_only"
            parsed["persistence"] = {"inserted": 0, "duplicates": 0, "persisted": 0}
            parsed["note"] = "CSV doğrulandı ve profiller hesaplandı; DATABASE_URL yapılandırılmadığı için kalıcı kayıt yapılmadı."
        return parsed
    except ValueError as exc:
        raise HTTPException(400, str(exc))
