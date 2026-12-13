# İzlenme ve Paketleme Oyun Kitabı

Dört kanalın ortak büyüme rehberi. Kanala özel plan: `channels/<kanal>/IZLENME.md`. Çelişkide sahibinin kuralları (`KURALLAR.md`, `ORTAK_KURALLAR.md`) üstündür.

**Tek ölçü:** bu iş daha çok insanın videoyu açmasını ya da daha uzun izlemesini sağlıyor mu? Sağlamıyorsa sona kalır.

---

## 1. Önce fikir
1. Aynı konuda son 1 yılda kanıtlanmış video bulunur: abonesine göre çok izlenen küçük kanal ve alanın en büyük kanalı (`playbooks/competitor-remake.md`).
2. Ortak yönleri alınır (konu, süre, başlık kalıbı, kapak düzeni, ilk 10 saniye); metin, soru, görsel ve müzik bizimdir.
3. Her kanalda **tek ana format** uzun süre sürdürülür. İncelenen büyük kanalların ortak yönü: bir formatı yüzlerce kez, her seferinde yeni içerikle yapmaları.
4. Zamansız konu seçilir; yıl yalnız izleyicinin aradığı yerde (sınav) yazılır.

## 2. Başlık ve kapak (tek paket)
- Başlık ve kapak, **video yapılmadan önce** yazılır. Güçlü bir paket çıkmıyorsa fikir değişir.
- Aranan kelime başlığın başında; seri numarası gerekiyorsa sonda (sahibinin kanal kuralı ayrıca bir düzen istiyorsa o uygulanır).
- Kapak başlığı tekrar etmez, tamamlar. Tek odak, 2-4 büyük kelime, yüksek karşıtlık.
- **Telefon testi:** kapak 160 piksel genişliğe küçültülür; yazı okunmuyor ya da konu anlaşılmıyorsa yeniden yapılır.
- Kapağın vaadi videoda vardır. Kaynağı olmayan oran yazılmaz ("%90 kalıyor" gibi).
- Kontrol: `core/scripts/yt_title_lint.py --title "<BAŞLIK>" --thumb "<KAPAK YAZISI>" --json`

## 3. İlk 30 saniye
- İlk kare ve ilk cümle, kapak ile başlığın vaadini karşılar. Selamlama, logo girişi ve kanal tanıtımı yok.
- Sözlü videoda kanca en çok 5 saniye; ses, yazı ve görüntü aynı şeyi söyler. Sonra hemen içerik.
- Uyku ve müzikte kanca yoktur: ses ve sahne ilk saniyeden tam hâliyle başlar.
- Kanca puanı: `core/scripts/yt_hookscore.py --hook "<ilk cümle>" --json`

## 4. Sonuna kadar izletme
- Açıklamalar kısa: tek cümle, tek neden. Uzayan açıklama izleyiciyi kaçıran ilk şüphelidir.
- Ekranda aynı görüntü uzun süre donmaz; her hareketin bir anlamı olur.
- Ortada ilerleme hissi verilir (kaçıncı soru, kaçıncı parça).
- Son cümle kanaldaki **belirli** bir sonraki videoya bağlanır; bitiş ekranında o video durur.

## 5. Yayın
1. Kapak, başlık, açıklama, bölümler, oynatma listesi, bitiş ekranı ve sabit yorum hazır olmadan yükleme yok.
2. Önce gizli yükleme; telif ve bildirim kontrolü; sahibinin izlemesi ve onayı; sonra yayın.
3. Açıklamanın ilk 2 satırı aranan kelimelerle videoyu anlatır. Açıklamada tek yönlendirme bağlantısı olur.
4. Bölüm adları içeriği söyler ("Giriş" değil), `00:00` ile başlar, en az 3 bölüm.
5. Etiket için zaman ve kredi harcanmaz; birkaç doğru etiket yeter (YouTube: etiketin keşfe etkisi çok az).
6. Saat: izleyicinin yoğun olduğu saatten yaklaşık 1 saat önce, `:15` ya da `:45`.
7. Shorts yalnız Pass Test kanallarında; her biri ilgili uzun videoya bağlanır.
8. Sıklık: kaliteyi koruyabildiğin, aksatmadığın tempo. YouTube, yüklemeler arası süre ile izlenme artışı arasında ilişki bulmadığını yazar; alışılandan seyrek yükleme ise düşüş nedeni olabilir.

## 6. Yayından sonra: ne zaman, neye bakılır

| Zaman | Bakılan | Karar |
| :--- | :--- | :--- |
| 48-72 saat | İlk 30 saniyede kalanlar, düşüşün olduğu saniye | Düşüş nerede ise sonraki videoda orası değişir |
| Yeterli gösterim gelince | Tıklanma oranı **ve** izlenme süresi birlikte | Tıklanma düşük, izleme iyi: kapak testi. Tıklanma iyi, izleme düşük: vaat ya da giriş sorunu |
| 2-3 hafta | Aynı kanalın diğer videolarıyla karşılaştırma | İyi giden formatın devamı yapılır; kötü gideni silme, aylar sonra da açılabilir |

- Yayının ilk saatlerindeki tıklanma oranıyla karar verilmez. YouTube'a göre kanalların yarısı %2-10 arasındadır; sabit eşik yoktur.
- Sonuç `channels/<kanal>/KAYIT.md` dosyasına yazılır; her videodan **tek** ders çıkarılır.

### Kapak ve başlık testi (YouTube "Test & Compare")
- En çok 3 seçenek, 2 haftaya kadar. Kazananı tıklanma değil **izlenme süresi payı** belirler.
- Her testte tek şey değişir. Test sürerken başlık ya da kapak elle değiştirilmez, test durur.
- Bütün kapaklar en az 1280x720 olur. Shorts ve gizli videoda çalışmaz.
- "Kazanan" çıkmadıysa sonuç kanıt sayılmaz.

## 7. vidIQ ile YouTube Studio çelişirse
1. YouTube politikası.
2. Sahibinin en son açık kararı.
3. Kanalın kendi ölçümü: önce kapak testi, sonra yeterli gösterimli istatistik.
4. YouTube Yardım Merkezi.
5. Studio'daki sohbet yardımcısı ve vidIQ koçu: ikisi de yalnız **tahmindir**, biri diğerinden üstün değildir. YouTube, sohbet yardımcısının cevaplarının kendi görüşü olmadığını yazar.

## 8. Para kazanmayı tehlikeye atma
- YouTube "özgün olmayan içerik" kuralı, kalıptan çoğaltılmış ve çok az değer katan videoları uygun görmez. Şablon aynı kalabilir; soru, açıklama, sahne, müzik ve kapak her videoda yeni olur.
- Yapay zekâ ile üretilmiş gerçekçi görüntü ve müzikte YouTube'un bildirim kutusu doldurulur.
- Para kazanma şartları Studio'nun "Para kazanma" sayfasından kontrol edilir; duyumla plan yapılmaz.
- İzlenme, abone satın alınmaz; sonuna kadar izlemeyecek kişiye bağlantı atılmaz.

Resmî kaynaklar: [başlık ve kapak ipuçları](https://support.google.com/youtube/answer/12340300), [kapak testi](https://support.google.com/youtube/answer/13861714), [tıklanma oranı](https://support.google.com/youtube/answer/7628154), [izleyici tutma](https://support.google.com/youtube/answer/9314415), [performans soruları](https://support.google.com/youtube/answer/141805), [etiketler](https://support.google.com/youtube/answer/146402), [para kazanma kuralları](https://support.google.com/youtube/answer/1311392), [sohbet yardımcısı](https://support.google.com/youtube/answer/16291691).
