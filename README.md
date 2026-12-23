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
- `POST /agf-memory` — geçmiş AGF favori kayıtlarını ve düşük AGF ile kazanılan yarışları özetler.
- `POST /score`
- `POST /rank` — isteğe bağlı `hidden_favorite_signals` alanıyla yardımcı Gizli Favori Radarı üretir.
- `POST /import/csv`

Her faktör 0–100 aralığında değerlendirilir. Eksik alanlar nötr 50 puanla hesaplanır ve güven yüzdesini düşürür; eksik veri gerçek ölçüm değildir. Geçmiş AGF Hafızası modülü, `/agf-memory` uç noktasında kullanıcı tarafından sağlanan geçmiş AGF sırası/yüzdesi ve bitiriş kayıtlarını analiz eder. Otomatik TJK geçmiş veri aktarımı henüz bağlı değildir; veri sağlanmadığında modül sonuç uydurmaz. Bu modül mevcut 25 faktör ağırlığını değiştirmeyen açıklayıcı bir ek analizdir. Gizli Favori Radarı; `recent_finishes`, `workout_score`, `jockey_form_score`, `weight_advantage_score` ve `track_distance_fit_score` alanlarından yalnızca sağlananları değerlendirir. En az iki sinyal ve 70+ ortalama güçlü sinyal, 60+ izlemeye değer olarak işaretlenir. Eşikler sezgiseldir; tahmin garantisi değildir ve ana puanı/sıralamayı değiştirmez. Kalıcı geçmiş veri deposu sonraki aşamadır.


<!-- deployment refresh 2026-12-23 -->
