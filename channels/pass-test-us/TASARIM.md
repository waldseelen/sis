# Pass Test US: Tasarım Tarifi

**Durum:** Aşağıdaki ölçüler asistan önerisidir; içerik sahibi bu görünümü henüz onaylamadı. Onay gelene kadar `KURALLAR.md` geçerlidir. Örnek çizim: `templates/pass-test/src/mock_calm.tsx`.

## Sahibinin kuralından ayrılan yerler (karar onun)
| Konu | Sahibinin kuralı | Bu öneri | Neden |
| :--- | :--- | :--- | :--- |
| Zemin | Neon yol şablonu | Koyu düz zemin, kenarda soluk camgöbeği ve sarı şerit | Tabela tek parlak öğe kalır, küçük ekranda yazı daha net |
| Kutular | Parlak neon çerçeve | 2 piksel ince çerçeve, parlama yok | Parlama tabela renkleriyle yarışıyor |
| Hareketli yol | Durağan resim olmaz | Zemin sabit; tabela, şık, çizgi ve altyazı hareketli | Dikkat soruda kalır |

Karar yolu: aynı sorudan 10 saniyelik iki örnek (neon ve sade) gösterilir. Neon seçilirse aynı ölçüler neon zemin üstünde kullanılır. Beyaz tahta iki durumda da yok.

## Renkler
| Yer | Renk |
| :--- | :--- |
| Zemin / kart | `#0E1117` / `#1F2633` |
| Kart çerçevesi | 2 px `#5B6B88` |
| Ana yazı / ikinci yazı | `#F2F4F7` / `#C3CBD6` |
| Harf kutusu, araba simgesi | `#FFCD00`, üstünde `#14181F` |
| Doğru şık | dolgu `#1F7A45`, çerçeve 4 px `#3DDC84`, beyaz onay işareti |
| Yanlış şık | 6 px `#FF4D4F` çizgi, kırmızı kutuda beyaz çarpı, yazı `#C3CBD6` |
| Kenar şeritleri | `#19D3E6` ve `#FFCD00`, %25 görünür, 6 px, kenardan 30 ve 48 px |

Tabelalar kendi resmî rengiyle kalır; üstüne filtre, parlama, gölge konmaz.

## Yerleşim (1920x1080; x, y, genişlik x yükseklik)
| Öğe | Yer |
| :--- | :--- |
| `PASS TEST` filigranı / `Question 1 of 30` | sol x 96, sağ x 1824'e yaslı; y 54-110; 36 / 40 px |
| Soru | x 96, y 180-260; 64 px, tek satır |
| Şık A, B, C | x 96, 984x160; y 300 / 484 / 668; köşe 20 |
| Harf kutusu | 88x88, şıkkın solunda |
| Yanlış şıkkın küçük tabelası | 120x120, şıkkın sağında; **yalnız şık çizilince** çıkar |
| Büyük tabela kartı | x 1128, y 170, 696x620; tabela en çok 560 px |
| Araba simgesi + açıklama | tabela kartının altı, y 830-1000; 48 px, ortalı, en çok 2 satır (~50 karakter) |
| Kalın altyazı | x 96, y 856-1000, 984 geniş; 48 px, en çok 2 satır |
| y 1026 altı | boş (oynatma çubuğu) |

- Yazı tipi **Overpass** (ücretsiz, ABD yol tabelası yazısına benzer): soru 800, şık 700, açıklama 600. Yedek: Inter.
- Şık 52 px, en çok ~24 karakter. Sığmazsa **üç şık birden** 46 px ve iki satır olur; yalnız uzun olan küçülürse cevabı ele verir.
- 36 px altında yazı yok. Kontrol: kare 390 px genişliğe küçültülüp okunur.

## Akış ve hareket (~28 saniye)
1. 0-0,3 sn: soru ve büyük tabela yumuşak geçişle gelir; tabela %96'dan %100'e büyür.
2. Şıklar okundukça sırayla belirir. Sayaç, çubuk ve sessiz bekleme yok.
3. Yanlış şık: çizgi soldan sağa 0,4 sn, çarpı, küçük gerçek tabela, altta tek cümle neden. İkinci yanlış aynı.
4. En son doğru şık yeşile döner (0,2 sn, %102 büyüyüp döner), tabelanın altında tek kural cümlesi.
5. Ekrandaki her kelime sesle en çok 0,30 sn fark eder. Sarsıntı, konfeti, yanıp sönme yok.
6. 10. ve 20. sorudan sonra 3 saniyelik ara kart: o bölümün adı ve 3 tabelası.

## Ses
- `en-US-AndrewNeural`, tek sabit hız (kilit 0,92), dakikada 120-130 kelime, satırda en çok 140.
- Müzik sözsüz, konuşmadan en az 20 dB kısık. Doğru cevapta tek yumuşak çan. Çizgi ve şık için ses yok.
- Üretimden önce kulakla denetlenecek kelimeler: "weight" ("wait" gibi), "Y intersection" ("why" gibi), "mph", "A" harfi.

## Tabela görselleri
Elle çizilmiş basit tabelalar kullanılmaz: şerit ve tekerlek çerçeveden taşıyordu. Resmî FHWA görselleri `templates/pass-test/public/fhwa-signs/` içinde (55 tabela). Yeni tabela aynı resmî kaynaktan, en az 1000 px alınır.

## Kapak (ChatGPT üretir)
- 1280x720 en az, tercihen 3840x2160. Karanlık ıslak yol; sol üstte küçük ABD bayrağı.
- Sol %45: iki satır kalın italik yazı, ilk satır beyaz, ikinci sarı, siyah kontur; 1280 genişlikte 130 px.
- Sağ %55: 8-12 düzenli, okunur ABD tabelası; 1. sorunun tabelası en büyük. Yazı tabelaya binmez. Sağ alt köşe boş (süre etiketi).
- Yok: dev kırmızı X ya da soru işareti, yüz, resmî DMV logosu, "Guaranteed", başlıkla aynı kelime.
- İstek kalıbı: "Dark wet night road, small US flag badge top left, huge bold italic text on the left in two lines with thick black outline: [LINE 1] (white) and [LINE 2] (bright yellow), no other added text. On the right, 10 accurate US road signs in neat rows, the [SIGN] largest. Text must not touch the signs. 16:9."
- Son kontrol: harfler tek tek okunur; her tabela gerçek ABD tabelasıyla karşılaştırılır; 160 px'e küçültülüp bakılır.

## Logo
Onaylı hâli (1.12) durur: araba, camgöbeği-yeşil-sarı, "PASS TEST", halkada bir kez küçük "DMV TEST". Kapağa konmaz (telefonda okunmuyor); videoda filigran vardır.
