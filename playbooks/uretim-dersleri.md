# Üretim Dersleri (tekrar etmeyecek hatalar)

Önceki yapımlarda yaşanan sorunlar ve kuralı. Kanala özel dersler `channels/<kanal>/KAYIT.md` içindedir. Yeni bir hata çıkınca buraya tek satır eklenir.

## İçerik
| Yaşanan | Kural |
| :--- | :--- |
| Bilgi doğrulaması en sona kaldı, hazır video çöpe gitti | Doğrulama her zaman ilk adım; bitmeden ses ve görüntü üretilmez |
| Doğru şık çoğu soruda en uzun şıktı, cevap belli oluyordu | Şıklar benzer uzunlukta yazılır |
| Yanlış şık açıklamaları uzadı, tempo düştü | Yanlış şık en çok 10, doğru cevap en çok 18 kelime |
| İçerik değişti, eski onay geçerli sayıldı | Değişen her madde yeniden doğrulanır |
| Kontrol yalnız teknik ölçüme baktı, sahibinin görsel kuralları atlandı | "Geçti" demeden önce kanalın `KURALLAR.md` dosyası madde madde videoyla karşılaştırılır |

## Ses
| Yaşanan | Kural |
| :--- | :--- |
| Ses hızlı ve kelime yutuyordu (dakikada 150-170 kelime) | Hedef dakikada 120-130 kelime, bir satırda en çok 140; tek sabit hız |
| Kelime zamanları tahminle yazıldı, yazı sesten kaydı | Zaman kaynağı sesin kendisidir; yazı sese göre hizalanır |
| Ücretsiz çevrimiçi ses uzun videonun ortasında bağlantıyı kesti | Uzun video için resmî Azure ücretsiz katmanı; diğeri yalnız kısa taslak |
| Bitmiş videonun sesi çok kısık çıktı (-21,6) | Yüklemeden önce ses seviyesi ölçülür; kısıksa görüntü yeniden yapılmadan yalnız ses yükseltilir. Tepe payı yetmiyorsa düz yükseltme sesi patlatır: tepe sınırlayıcı kullanılır ve yeniden ölçülür |

## Görüntü
| Yaşanan | Kural |
| :--- | :--- |
| Yazı ekrandan taştı | En uzun metinli 2 sahne önce örnek kare olarak alınır |
| Yazı bilgisayarda okunuyor, telefonda okunmuyordu | Örnek kare telefon boyutunda da kontrol edilir |
| Eski sürümden kalan süre, hız ve plan yeni videoya taşındı | Her iş başında devralınan ayarlar listelenir ve kontrol edilir |
| Uzun video tek parça yapılırken saatler kaybedildi | Parça parça üretilir; görüntü ve ses ayrı yapılıp sonda birleştirilir |

## Çalışma biçimi
- Engel çıkınca beklenmez: başka yol denenir, sıradaki iş ilerletilir.
- Aynı soru sahibine ikinci kez sorulmaz; cevap ilgili kanal dosyasına yazılır.
- Bitmiş video rafta bekletilmez: eksik listesi çıkarılır, kapatılır, onaya sunulur.
