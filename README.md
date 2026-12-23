# AT YARIŞI PRO 25 FACTOR

FastAPI tabanlı 25 faktör puanlama, CSV içe aktarma ve tarihsel performans profili API'si.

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
- `POST /performance-profile` — sağlanan sonuçlardan pist, mesafe bandı ve yarış grubu istatistikleri üretir.
- `POST /score`
- `POST /rank`
- `POST /import/csv` — 25 faktör yarış CSV'si.
- `POST /import/uat-results` — UA Racing sonuç arşivinden dışa aktarılan CSV'yi normalize eder; at bazında pist/mesafe/grup profili çıkarır.

## UA Racing veri bağlantısı
Kaynak: https://uatracing.com/races_results.html

UA Racing sonuç sayfası tarayıcı JavaScript'i gerektiriyor ve sayfanın herkese açık HTML içeriği belgelenmiş bir veri API'si sunmuyor. Bu nedenle uygulama, belgelenmemiş bir endpoint'i tahmin ederek otomatik çekim yapmaz. İlk aşamada UA Racing arşivinden indirilen/dışa aktarılan CSV, `POST /import/uat-results` uç noktasına yüklenir. Beklenen temel alanlar: at adı, bitiriş sırası; isteğe bağlı alanlar: tarih, hipodrom, koşu no, jokey, antrenör, mesafe, pist, grup, katılımcı sayısı, ganyan ve derece. Türkçe başlıklar ve virgüllü sayılar desteklenir.

Bu uç nokta şu an önizleme/profil üretir; kalıcı veritabanına yazmaz. Otomatik veri çekimi ve kalıcı tarihsel depo ayrı entegrasyon aşamalarıdır. Eksik veya kaynakta bulunmayan veriler tahmin edilmez.

Her faktör 0–100 aralığında değerlendirilir. Eksik alanlar nötr 50 puanla hesaplanır ve güven yüzdesini düşürür; eksik veri gerçek ölçüm değildir. Gizli Favori Radarı yardımcı analizdir; ana 25 faktör puanını değiştirmez.
