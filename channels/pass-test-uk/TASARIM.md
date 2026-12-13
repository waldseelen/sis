# Pass Test UK — tasarım reçetesi

Asistan önerisidir; sahibi henüz onaylamadı. `KURALLAR.md` kazanır. Amaç iki şey: kapakta tıklatmak, videoda telefonda ve televizyonda zorlamadan okutmak. Renk ve yazı tipleri kanal kilidinden alındı, değiştirilmedi.

## Renkler
| Yer | Renk | Okunurluk (hesap) |
|---|---|---|
| Zemin | `#0B1F3A`, kenarlara doğru `#081221` | - |
| Zemindeki yazı | `#F8FAFC` | 15,8:1 |
| Vurgu: soru numarası, ilerleme çizgisi, tabela çerçevesi | `#F5C518` | 10,1:1 |
| Şık kartı / yazısı | `#F8FAFC` / `#0B1F3A` | 15,8:1 |
| Yanlış şık: üst çizgi | `#D4351C`, 6 px; yazı `#4A5568` | 4,6:1 ve 7,2:1 |
| Doğru şık | dolgu `#0F7A52`, yazı ve tik beyaz | 5,3:1 |

- Doğru ve yanlış yalnız renkle anlatılmaz: yanlışta çizgi, doğruda tik de vardır.

## Yazı (1920x1080)
| Öğe | Yazı tipi | Boy | Sınır |
|---|---|---|---|
| Soru | Inter 800 | 64 (2 satırda 56) | 100 harf |
| Şık | Inter 700 | 52 (2 satırda 44); dördü hep aynı boy | 45 harf |
| Açıklama | Inter 500, anahtar sözcük 800 | 44 | yanlışta 10, doğruda 18 kelime |
| "Question 12/50", sınav adı | Oswald 600 | 40 | - |

36 px altında okunacak yazı yok.

## Yerleşim (px)
| Bölge | x | y |
|---|---|---|
| Union Jack 84x50 ve sınav adı | 96 | 48-98 |
| "Question N/50" | sağa dayalı, 1824 | 48-98 |
| İlerleme çizgisi, 8 px | 96-1824 | 120 |
| Soru | 96-1824 | 150-290 |
| 4 şık, tek sütun; her biri 984x140, ara 24 | 96-1080 | 330-962 |
| Tabela ya da konu görseli | 1128-1824 | 330-750 |
| Açıklama, tabelanın altında | 1128-1824 | 774-962 |

- Yanlış şıkkın küçük tabelası 104x104, kartın sağ ucunda; şık çizilirken belirir, önceden görünmez.
- Tabelasız soruda sağ alana konuya uygun ChatGPT sahnesi gelir; boş kutu bırakılmaz.
- Sol altta sayaç ya da boş kutusu bulunmaz; 980 px altı altyazı için boş kalır.
- İki dilli Life in the UK sürümünde Türkçe, İngilizcenin altında 36 px.

## Hareket (ses neyi söylüyorsa o belirir)
1. Soru 0,2 sn'de belirir; şıklar okundukça tek tek gelir.
2. Her yanlışta çizgi 0,25 sn'de soldan sağa çekilir, küçük tabela ve kısa neden birlikte çıkar.
3. Doğru şık en sonda yeşile döner, tik çizilir, kart en çok 1,03 büyür.
4. Sorular arası 0,4 sn. Sessiz bekleme, titreme, parlama yok. Ses ile yazı farkı en çok 0,30 sn.
5. Sağ görsel çok yavaş hareket eder; tabelanın biçimi ve rengi bozulmaz.

## Ses
- Sonia (`en-GB-SoniaNeural`), hız 0,94, bütün videoda tek hız; yaklaşık 130 kelime/dk (ölçülmüş örnek).
- Seviye -16 ile -14 LUFS, tepe en çok -1 dBTP. Doğru cevapta tek kısa yumuşak ses.
- Müzik yok (UK kuralı da yok); istenirse konuşmanın en az 20 dB altında, sözsüz ve hakkı temiz.

## Kapak (1280x720 ya da üstü; görsel ChatGPT'den)
- Union Jack sol üstte, en az 150 px genişlikte. Tek odak: 420 px tabela, nesne ya da 300 px dev "24".
- 2-4 kelime, en çok iki satır, Oswald 700, 130-170 px, biri beyaz biri `#F5C518`. En küçük yazı 56 px.
- Zemin lacivert İngiliz yolu (theory) ya da sade lacivert (Life in the UK). Sağ alt 220x90 px boş.
- Seri aynı düzeni korur; her videoda tabela, nesne ve soru değişir. Telefonda 2 cm boyunda okunmuyorsa geçmez.
- Yok: kırmızı X, "Official", "Real", taç, GOV.UK / DVSA logosu, yüzde iddiası, yazı yığını.

## Tabela görselleri
GOV.UK [Traffic sign images](https://www.gov.uk/traffic-sign-images) kullanılır. Açıklamaya yazılır: "Traffic signs: Crown copyright, Open Government Licence v3.0". ABD tabelası kullanılmaz.

## KURALLAR'dan ayrılan ya da onun söylemediği yerler
| Konu | Kuralda | Burada |
|---|---|---|
| Soru şablonu | ChatGPT'nin hazırladığı şablon | Ölçüler önerildi; şablon görseli ChatGPT'ye bu ölçülerle yaptırılıp onaya sunulmalı |
| Kapakta tabela sayısı | UK için kural yok (ABD'de çok sayıda) | Tek büyük odak; çok tabelalı kapakla A/B testi yapılabilir |
| Yanlış şıkta X | X yasağı kapak için yazılı | Videoda da X yok; yalnız kırmızı çizgi |
| Araştırmadaki açık krem tema, sayaç, "yalnız en güçlü yanlışı açıkla" | Beyaz tahta yok, geri sayım yok, yanlışların hepsi açıklanır | Alınmadı |
