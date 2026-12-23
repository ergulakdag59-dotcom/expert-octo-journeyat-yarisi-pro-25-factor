from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
import csv, io
from .scoring import rank_horses, score_horse, FACTOR_WEIGHTS

app = FastAPI(title="AT YARIŞI PRO 25 FACTOR", version="0.1.0")

class Horse(BaseModel):
    name: str
    horse_number: str | None = None
    factors: dict[str, float] = Field(default_factory=dict)

@app.get("/health")
def health():
    return {"status":"ok","service":"AT YARIŞI PRO 25 FACTOR"}

@app.get("/factors")
def factors():
    return {"count":len(FACTOR_WEIGHTS),"weights":FACTOR_WEIGHTS,"weight_total":sum(FACTOR_WEIGHTS.values())}

@app.post("/score")
def score(horse: Horse):
    return {"name":horse.name, **score_horse(horse.factors)}

@app.post("/rank")
def rank(horses: list[Horse]):
    return rank_horses([h.model_dump() for h in horses])

@app.post("/import/csv")
async def import_csv(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400,"Yalnızca CSV dosyası kabul edilir.")
    try:
        raw=(await file.read()).decode("utf-8-sig")
        rows=list(csv.DictReader(io.StringIO(raw)))
        if not rows: return {"count":0,"horses":[]}
        result=[]
        for row in rows:
            name=row.get("name") or row.get("at_adi") or row.get("At Adı") or "İsimsiz"
            factors={}
            for key in FACTOR_WEIGHTS:
                if row.get(key) not in (None,""):
                    try: factors[key]=float(row[key])
                    except ValueError: pass
            result.append({"name":name,"horse_number":row.get("horse_number") or row.get("At No"),"factors":factors})
        return {"count":len(result),"horses":rank_horses(result)}
    except UnicodeDecodeError:
        raise HTTPException(400,"CSV UTF-8 kodlamasında olmalıdır.")
