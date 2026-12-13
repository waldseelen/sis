# Pass Test UK — soru bankası

| Dosya | Soru | Seri | Durum |
|---|---|---|---|
| `theory-mock-2-v4.json` | 50 | Ehliyet teorisi | Video üretildi, yayınlanmadı; teftiş **tamamlanmadı (5'te 4)** |

Life in the UK soruları başka bir çalışmada hazırlanıyor; teftişi bitince buraya ayrı dosya olarak eklenir.

## Kaynak
- Sorular kanalın kendi cümleleridir. Bilgi kaynağı: GOV.UK Highway Code / DVSA, Büyük Britanya. Kontrol kaydı: 13.12.2026.
- Kural numarası yalnız kayıtta soruya bağlı yazılmışsa var (8 soru); gerisinde "exact rule not recorded" yazar.
- Resmî ya da başka sitelere ait soru metni bu klasöre konmaz.

## Teftişin dürüst durumu
| `review_status` | Soru | Anlamı |
|---|---|---|
| `seen_by_4_of_5` | 35 | Metin hiç değişmedi; ChatGPT, DeepSeek, Gemini, Perplexity gördü. Grok yok |
| `revised_seen_by_chatgpt_only` | 13 | İtirazdan sonra düzeltildi; yeni hali yalnız ChatGPT gördü |
| `not_seen_final_wording` | 2 | 14 ve 48: son hali hiçbiri görmedi |

Gemini gerekçe yazmadan, Perplexity özet gerekçeyle onayladı. Beş yapay zekâ teftişi **geçti denemez**.

## Alanlar
- `options` sırası A, B, C, D. `answer_index` 0'dan başlar; `wrong_reasons` anahtarları da aynı sıradır.
- `sign`: tabelanın sözlü tarifi, yoksa `null`. `used_in`: sorunun geçtiği video. Yeni soru yazmadan önce bu dosyada aranır.

## Bilinen kusurlar (metin videodaki gibi bırakıldı)
- 8 ve 27 yalnız Büyük Britanya için doğru.
- 22, A şıkkı dil hatası: "Stay back and not try" → "Stay back and do not try".
- 28 soruda doğru şık en uzun şık; 9'unda (9, 22, 28, 33, 35, 40, 43, 47, 48) açıkça belli.

## Konu haritası ve sıradaki boşluklar
Sınavın 14 konusu. "Boşluk" = Mock 2'de olmayan alt konular; yeni sorular buradan ve özgün cümleyle yazılır. Theory Test 1 ve 2 ile tekrar ayrıca kontrol edilir.

| Konu | Mock 2 | Boşluk |
|---|---|---|
| Alertness | 2 | Kör nokta, aynalar, navigasyon, köprü ve kavşakta görüş |
| Attitude | 2 | Puffin kavşağı, öncelik, selektör, otobüse yol verme, takip mesafesi |
| Safety and your vehicle | 3 | Akü, yağ, koltuk ve başlık ayarı, çocuk koltuğu, yakıt tasarrufu |
| Safety margins | 4 | Buz, kar, sis, yan rüzgâr, sel suyu, karşı akımlı yol |
| Hazard awareness | 3 | Alkol ve ilaç, yorgunluk, park etmiş araçlar, yol çalışması |
| Vulnerable road users | 5 | Okul geçidi görevlisi, yaşlı yaya, beyaz baston, motosiklet |
| Other types of vehicle | 3 | Tramvay, otobüs, uzun araç sollama, rüzgârda yüksek araç |
| Vehicle handling | 3 | Gece sürüşü, kasis, tek şeritli yol, boşta gitme |
| Motorway rules | 3 | Yansıtıcı renkleri, emergency area, değişken hız, çekiciyle hız |
| Rules of the road | 4 | Hız sınırları, park, hemzemin geçit, bisiklet ve otobüs şeridi |
| Road and traffic signs | 11 | Yol çizgileri, hız tabelaları, polis ve sürücü el işaretleri |
| Documents | 2 | Sigorta, vergi, SORN, V5C, yeni sürücü kuralı |
| Incidents and emergencies | 4 | Tünel, lastik patlaması, yanık, kanama, dörtlü flaşör |
| Vehicle loading | 1 | Römork, karavan, aşırı yük, çocuk ve yük sorumluluğu |

Gerçek sınavda 3 soru kısa video üzerinden gelir; bu biçim henüz hiç yapılmadı.
