# AT YARIŞI PRO 25 FACTOR

FastAPI tabanlı ilk API iskeleti: 25 faktör puanlama ve CSV içe aktarma.

## Yerel çalıştırma
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API dokümantasyonu: `/docs`

## Uçlar
- `GET /health`
- `GET /factors`
- `POST /score`
- `POST /rank`
- `POST /import/csv`

Her faktör 0–100 aralığında değerlendirilir. Eksik alanlar nötr 50 puanla hesaplanır ve güven yüzdesini düşürür; eksik veri gerçek ölçüm değildir. Bu sürüm henüz TJK'dan otomatik veri çekmez; resmî entegrasyon ve kalıcı geçmiş veri deposu sonraki aşamadır.


<!-- deployment refresh 2026-12-23 -->
