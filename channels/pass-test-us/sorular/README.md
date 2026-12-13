# Soru Bankaları (Pass Test US)

**Beş yapay zekâ teftişi hiçbir soruda tamamlanmadı.** Hiçbir soru bu hâliyle üretime giremez; önce `scripts/fact_check_sis.py` ile 5 ayrı teftişçi, sonra gerçek tabela görseliyle göz kontrolü yapılır.

| Dosya | Soru | İçerik | Kullanım durumu |
| :--- | ---: | :--- | :--- |
| `isaretler-temel.json` | 43 | En sık çıkan ABD tabelaları, şekil ve renk | 38'i yayınlanmış videolarda: aynı cümleyle tekrar edilmez. 5'i (`us-rp...`) yeni |
| `isaretler-ileri.json` | 59 | Daha az bilinen ABD tabelaları | Yayın kaydı yok. **Eksik:** açıklama ve yanlış şık nedeni yok |
| `ca-gece-hava-acil.json` | 18 | California: kayma, sel, far, gece, acil durum | Video üretildi, yayın kaydı yok. Tabela sorusu değil |
| `ca-yayinlanmis.json` | 107 | California genel kurallar | Yayınlandı. Yalnız tekrar kontrolü ve yeni soru fikri için |
| **Toplam** | **227** | | |

## Alanlar
`id`, `state`, `topic`, `question`, `options` (3 şık), `answer_index` (0 = A), `explanation`, `wrong_reasons` (şık numarası → neden), `sign` (MUTCD kodu ve görsel adı), `option_signs` (her şıkkın gerçek tabelası), `source`, `review_status`, `used_in`.

Teftiş aracı cevabı `answer` adıyla bekler; aktarırken `options[answer_index]` yazılır.

## Teftiş durumu (`review_status`)
| Değer | Anlamı |
| :--- | :--- |
| `seen_by_3_of_5_text_only` | 11-12.12'de üç yapay zekâ (biri asistanın kendisi) yalnız metne baktı. ChatGPT ve Gemini 30 sorunun 28'ini uygun buldu; ikişer itirazları resmî tabloyla yanlış çıktı. Tabela görselini görmediler |
| `answer_seen_by_2_of_5_text_reworded` | Gece bankası. ChatGPT 30 cevabın 30'unu, Gemini 27'sini uygun buldu; açıklamalar 13.12'de yeniden yazıldı ve **yeni metne kimse bakmadı** |
| `answer_seen_by_1_of_5_text_reworded` | Cevaba bir yapay zekâ baktı; açıklama yeniden yazıldı, yeni metne bakılmadı |
| `seen_by_1_of_5` | Tek bağımsız bakış ya da tek yapay zekâ onayı |
| `incomplete_seen_by_1_of_5` | Tabela adı kontrol edildi; soru eksik |

## Kullanmadan önce düzeltilecekler
1. **Yeni soru cümlesi:** yayınlanmış bilgi yeniden sorulacaksa cümle, şıklar ve açıklama değişir ("Which sign means...?", "What must you do here?").
2. **İleri tabelalar:** yanlış şıkların çoğunun gerçek tabelası yok ("Car wash ahead"). Kanal kuralı gerçek tabelayı gösterdiği için yanlış şıklar gerçek ABD tabelalarından yeniden seçilir.
   Önce sınavda işe yarayanlar: R10-7, R10-17a, R1-6, W3-4, R4-16, R10-5, W8-18, W8-16, W8-25, R8-7, R4-10, W13-2, R2-3, R9-1. Feribot, kütüphane, geri dönüşüm gibi nadirler sona kalır.
3. **Doğru şık fazla uzun:** ileri tabelalarda 59 sorunun 38'inde, gece bankasında 18 sorunun 14'ünde doğru şık en uzun ya da en uzunlardan biri. Uzunluklar dengelenir.
4. **Yanlış şık nedenleri:** gece bankasında cevabı söyleyen 11 neden değiştirildi; `ca-yayinlanmis.json` içinde hâlâ var. Neden cümlesi doğru şıktaki sayı ve kelimeyi söylemez.
5. **Uzunluk:** temel bankada 22 açıklama 52 karakteri geçiyor; ekrandaki iki satıra sığması için kısaltılır. Şık sınırı ~24 karakter.
6. **California soruları** üretimden önce güncel resmî kitaptan yeniden kontrol edilir. Kitaba çok benzeyen 47 açıklama kendi cümlemizle yazıldı; kitap metni buraya kopyalanmaz.

## Kaynaklar
- Tabelalar: [FHWA MUTCD 11. baskı](https://mutcd.fhwa.dot.gov/kno_11th_Edition.htm); bölüm ve sayfa her soruda. Görseller `templates/pass-test/public/fhwa-signs/`.
- California: [California Driver's Handbook](https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/), 1.12.2026'da okunan çevrimiçi sürüm.
- Texas, Florida ve New York videolarının soru metinleri arşivde bulunamadı.

## Çıkarılan sorular (14)
- Cevabı tartışmalı: otoyolda bırakılan araç kaç saat sonra çekilir (4 saat ve 24 saat şıkları birlikte doğru).
- Tekrar: ileri listedeki R11-2 (temel bankada var).
- Yayınlanmış sorularla aynı bilgiyi soran 12 gece sorusu: ABS'siz kayma, gölgede buz, karda saplanma, sel sonrası fren, asfalttan çıkma, aşırı sıcak, rayda kalma (2), karşı far, tek farlı araç, trafik durdurma, garajda karbon monoksit.
- Ayrıca 14 eski soru, aynı metinle temel bankada olduğu için ikinci kez alınmadı.
