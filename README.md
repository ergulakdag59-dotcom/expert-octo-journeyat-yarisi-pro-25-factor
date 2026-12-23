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
- `POST /import/uat-results` — UA Racing sonuç arşivinden dışa aktarılan CSV'yi normalize eder, at profili çıkarır ve DATABASE_URL ayarlıysa PostgreSQL'e kalıcı, tekrarları önleyen kayıt yapar.

## UA Racing veri bağlantısı
Kaynak: https://uatracing.com/races_results.html

UA Racing sonuç sayfasının herkese açık metni, sayfanın JavaScript gerektirdiğini gösteriyor; bu incelemede belgelenmiş, dışarıdan kullanılabilir bir sonuç API'si doğrulanamadı. Bu nedenle uygulama belgelenmemiş bir endpoint'i tahmin ederek otomatik çekim yapmaz. İlk aşamada arşivden izin verilen şekilde dışa aktarılan CSV, `POST /import/uat-results` uç noktasına yüklenir.

Beklenen temel alanlar: at adı, bitiriş sırası; isteğe bağlı alanlar: tarih, hipodrom, koşu no, jokey, antrenör, mesafe, pist, grup, katılımcı sayısı, ganyan ve derece. Türkçe başlıklar ve virgüllü sayılar desteklenir.

### PostgreSQL
`DATABASE_URL` tanımlıysa ilk içe aktarma sırasında `historical_race_results` tablosu ve sorgu indeksleri otomatik oluşturulur. Aynı satırın tekrar içe aktarılması SHA-256 satır anahtarıyla engellenir. `DATABASE_URL` tanımlı değilse uç nokta yalnızca önizleme üretir; kayıt yapmaz.

Render'da uygulama ile veritabanını aynı bölgede tutup internal connection string kullanın. Mevcut ücretsiz veritabanı Frankfurt'ta, API servisi Oregon'dadır; bu iki kaynak aynı bölgede olmadığı için doğrudan internal bağlantı kullanılamaz. Veritabanı 21 Ocak 2027'de sona erecek ücretsiz plandadır. Kalıcı üretim arşivi için bölge ve plan kararı verilmeden DATABASE_URL eklenmemelidir.

## Veri kalitesi ve model
Her faktör 0–100 aralığında değerlendirilir. Eksik alanlar nötr 50 puanla hesaplanır ve güven yüzdesini düşürür; eksik veri gerçek ölçüm değildir. Gizli Favori Radarı yardımcı analizdir; ana 25 faktör puanını değiştirmez.
