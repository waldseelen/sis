# PROGRESS.md — Durum ve Kısa Geçmiş

Ayrıntılı eski kayıtlar sürüm geçmişindedir. Burada yalnız bugünkü durum ve kalan iş durur.

## Kanallar (13.12.2026)

| Kanal | Durum | Yayına en yakın iş | Önündeki engel |
| :--- | :--- | :--- | :--- |
| `pass-test-uk` | yayında | Theory Test Mock 2 (50 soru) | `channels/pass-test-uk/KAYIT.md` içindeki 9 maddelik liste |
| `pass-test-us` | yayında | 30 tabela videosu yeniden kurulacak | 25 sorusu yayınlanmış videodan; yeni soru cümlesi ve teftiş gerekir |
| `sleep` | planlandı | Karlı kulübe, 2 saat | Özgün müzik ve hareketli sahne |
| `after-dark` | planlandı | Vol. 01, hazır vokalli şarkılardan | Sahibinin kulak seçimi ve indirme hakkı |

## Kalan altyapı
- YouTube bağlantısı kurulmadı; o zamana kadar elle gizli yükleme (`OAUTH_KURULUM.md`).
- Resmî Azure ses anahtarı yok; uzun anlatım üretiminin engeli bu.
- Teftiş için beş ayrı yapay zekâdan yalnız Gemini otomatik; diğerleri sohbetten elle alınır.

## Son değişiklikler
- **13.12.2026, dağıtım:** eski arşivden yararlı olan bilgi kanallara dağıtıldı (`IZLENME.md`, `TASARIM.md`, `KAYIT.md`, soru bankaları, hikâye ve müzik tarifi). Oyun kitapları izlenme önceliğiyle yeniden yazıldı. Pass Test şablonu depoya alındı. `meditation_loop.py` birden çok parçayı birleştirir, aşırı tekrarı reddeder. `fact_check_sis.py` soru bankalarını doğrudan okur.
- **13.12.2026, kanallar:** stüdyo 4 gerçek kanala indirildi; sahibinin kuralları kanal klasörlerine yazıldı.
- **13.12.2026, kapılar:** aşama kapıları, kanal kilitleri ve iş kuyruğu kuruldu.
- **24.11.2026:** depo ve çekirdek bağlantısı kuruldu; ücretli ses ve müzik araçları yasaklandı.
