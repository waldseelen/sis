# Cozy Ambience — tasarım

**Durum:** asistan önerisidir. Kanal sahibinin karar vermediği yerleri doldurur; `KURALLAR.md` ile çelişirse o kazanır. Farklar en altta.
Dayanak: 8 başarılı uyku videosunun kare ve kapak ölçümü (13.12.2026). Videolar baştan sona izlenmedi ve dinlenmedi.

## Sahne
- Tek dünya: soğuk, mavi bir gece dışarıda; içeride tek sıcak ışık. Her videoda başka yer (liste: `IZLENME.md` bölüm 8).
- Fotoğraf gibi gerçek. İnsan yüzü, el, okunur yazı, saat kadranı, yakın plan piyano tuşu yok (yapay zekâ hatası en çok burada belli olur).
- Gölge yönü, yansıma, pencere çerçevesi, mum sayısı tek tek kontrol edilir.
- Şömine olabilir ama sesi yoktur; başlıkta "fireplace" geçmez (izleyici çıtırtı bekler).
- 25-30 dakikada bir aynı yerin yeni açısı ya da saati; geçiş 20-30 saniye, fark edilmeyecek kadar yavaş. 2 saatlik videoda en az 4 sahne.

## Hareket
- Müzik videosu: kamera sabit. Sahnenin içinde 2-3 küçük gerçek hareket: kar, alev, perde, buhar, su parıltısı, sis. Yalnız yakınlaşma hareket sayılmaz.
- Üç hareketin tekrar süresi farklı ve birbirine bölünmez: örnek 37, 53, 71 saniye. Böylece birleşik görüntü aynı anda başa dönmez.
- Ters oynatma, ileri-geri döngü, donup kalan kare yok. 8 saniyelik bir klip 3 saatte 1.350 kez döner; bu kabul edilmez.
- Yanıp sönen fener, şimşek, hızlı geçen ışık yok.
- Kıyas: ölçülen popüler bir Stoa konuşma videosunda 8 dk 20 sn'de yaklaşık 70 kesme var, ortanca çekim 6 saniye. Bu uyanık tutan tempodur; uyku videosunda kesme yoktur.

## Renk ve karanlık
| Rol | Renk | Alan |
|---|---|---|
| Gece zemini | `#070B16` | yaklaşık %60 |
| Lacivert | `#0E1A33` | yaklaşık %30 |
| Arduvaz mavi | `#1C2E4F` | en çok %9 |
| Gümüş ışık | `#C0C8D4` | %1 civarı (ay, yansıma) |
| Sıcak lamba | doğal kehribar, kısık | tek küçük nokta |

- Parlak, doygun mavi ve camgöbeği yok: aynı parlaklıkta mavi ışık kehribardan daha uyarıcı.
- Video parlaklığı (100 üzerinden): açılışta 12-15, 5. dakikaya kadar 8-12, 30. dakikadan sonra yavaşça 3-5. Rakip videolar 1,3 ile 20,5 arasında.
- Telefonda, karanlık odada, en düşük ekran ışığında bakılır: sahne seçilmeli, odayı aydınlatmamalı.
- Gizli yüklemeden sonra gökyüzünde renk basamağı aranır; varsa hafif, sabit görüntü kumlanması eklenir.

## Ekranda
- Video içinde yazı, logo, çerçeve, ses çubuğu, bitiş ekranı yok. Ölçülen 16 karenin hiçbirinde yazı yok.
- Son 30-60 saniye görüntü ve ses birlikte söner.

## Ses
| Ne | Değer |
|---|---|
| Bitmiş video yüksekliği | -18 LUFS (kilit aralığı -19 ile -17) |
| Tepe | hedef -3 dBTP, asla -1 dBTP üstü değil |
| Hikâyede zemin müziği | anlatımın %15-20'si (yaklaşık 14-16 dB altında), inip çıkmaz |

- Piyano: yumuşak keçeli, yavaş, seyrek; en çok birkaç çalgı. Vurgulu giriş, yükselen bölüm, sürpriz akor yok.
- Parçalar arasında 2-4 saniye çapraz geçiş, nota sustuktan sonra. Aynı parça sırası üst üste tekrarlanmaz.
- Sessiz yerlerde kulaklıkla taban hışırtısı aranır. Sesin tamamı değilse bile her parça ve her geçiş gerçekten dinlenir.
- Yüklenen video telefonda "Stable volume" açık ve kapalı dinlenir.

## Kapak
- ChatGPT ile üretilen, videodaki yerin daha aydınlık hali; parlaklık 20-30.
- Yazı en çok 4 kelime, kalın Cormorant Garamond, `#EFECE6`, hafif koyu gölge. İnce harf küçük boyda kaybolur.
- Yazı koyu boş alanda (çoğunlukla sol), sıcak ışık karşı tarafta. Sağ alt köşe boş. Logo, kenarlık, neon, heykel yok.

## Kanal sahibinin kurallarından farklar (onay bekler)
| Konu | Kuralı | Öneri | Neden |
|---|---|---|---|
| Yağmur görüntüsü | Olabilir | İlk 10 videoda yok; kar ve sis | Yağmur gören yağmur sesi arar, o ses yasak |
| Kararan ekran | Kural yok | 30. dakikadan sonra daha koyu | Karanlık oda; izlenmeye etkisi sınanmadı |
| Süre | Hedef 12 saat | 2-3 saat ile başla | 13.12 stratejisiyle aynı |
| Netlik | 4K | 4K üret; kanal kilidi 1080p kaldıkça 1080p yükle | Kilidi değiştirmek sahibinin komutuna bağlı |
| Hikâye görüntüsü | Tek sahne, yavaş kaydırma | Aynı yerin 3-5 köşesi, çok yavaş geçiş | İncelenen iki hikâye birden çok sahne kullanıyor |
| Ses yüksekliği | Roma ambiyansı referansı -15 LUFS | Piyano ve hikâyede -18 | Kanal kilidi; gece daha yumuşak |
| Enerji 400 Hz altında | Roma ambiyansı için | Piyanoya uygulanmaz | Piyano boğuk kalır |
