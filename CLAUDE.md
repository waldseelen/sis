# CLAUDE.md — `sis` Çok Kanallı Yapım Stüdyosu Anayasası

Bu çalışma alanı **4 YouTube kanalını** (`pass-test-us`, `pass-test-uk`, `sleep`, `after-dark`) tek elden yöneten otonom yapım fabrikasıdır. Çekirdek motor (`CONTENTY`): varsa `core/scripts/`, yoksa `../CONTENTY/scripts/` kullanılır. Teknik sahibi **Buğra**, operatör **içerik üreticisidir (teknik jargon gösterme)**.

## §0. Birinci Öncelik: Görünürlük ve İzlenme
- Her kararda önce şu sorulur: bu iş daha çok insanın videoyu açmasını ya da daha uzun izlemesini sağlıyor mu? Sağlamıyorsa sona kalır.
- Sıra: **yayına yakın videoyu bitir** → kapak ve başlığı güçlendir → yeni video yap → araç ve altyapı. Bitmiş video rafta bekletilmez; eksikleri kapatılıp onaya sunulur.
- Başlık ve kapak fikri, video yapılmadan önce yazılır (`channels/<kanal>/IZLENME.md`).
- Yayından sonra ölçüm `channels/<kanal>/KAYIT.md` dosyasına yazılır ve sonraki videoyu değiştirir.
- Bu öncelik doğruluk teftişini, telif kurallarını ve sahibinin yayın onayını **aşamaz**.

## §1. Oturum Başlangıcı (1 İş = 1 Temiz Sohbet)
- Her video işi için yeni sohbet aç; uzun tek sohbette birden fazla video biriktirme.
- Açılışta **yalnızca** şu 3 küçük dosyayı oku:
  1. `state/queue.json` (kuyruk durumu)
  2. Aktif kanal kilidi `channels/<kanal>.json` (salt-okunur) + gerekiyorsa `channels/<kanal_klasoru>/CHANNEL.md`
  3. Aktif iş durumu `jobs/<job_id>/state.json` (varsa)
- `logs/events.jsonl` dosyasını oturum başında **asla okuma**; yalnızca olay ekle.

- **Zorunlu (her işte):** `channels/ORTAK_KURALLAR.md` ve aktif kanalın `channels/<kanal>/KURALLAR.md` dosyası okunur. Kanal sahibinin kuralları bu dosyadaki genel varsayılanlarla çelişirse sahibinin kuralı geçerlidir.
- **İşe göre okunacak ek dosya (hepsini birden okuma):**

| İş | Dosya |
| :--- | :--- |
| Fikir, başlık, kapak, yayın planı | `channels/<kanal>/IZLENME.md`, `playbooks/growth-and-packaging.md` |
| Görüntü ve kapak tasarımı | `channels/<kanal>/TASARIM.md` |
| Daha önce ne yapıldı, ne tekrar edilmez | `channels/<kanal>/KAYIT.md` |
| Soru seçimi (Pass Test) | `channels/<kanal>/sorular/README.md` |
| Uyku hikâyesi / müzik | `channels/sleep/HIKAYE_FORMULU.md`, `channels/after-dark/MUZIK_TARIFI.md` |
| Rakip inceleme | `playbooks/competitor-remake.md`, `scripts/rakip_analiz.py` |
| Ses ve müzik aracı | `playbooks/tts-and-music-stack.md` |
| Üretime başlamadan | `playbooks/uretim-dersleri.md` |
- `IZLENME.md` ve `TASARIM.md` öneridir; `KURALLAR.md` ile çelişirse `KURALLAR.md` geçerlidir.

## §2. Operatör Kısa Komutları
- `DEVAM`: Rapor verme; `state/queue.json` içindeki aktif işin sıradaki aşamasını hemen çalıştır.
- `YENI <kanal> <konu>`: `init_project.py --channel channels/<kanal>.json` ile iş aç, `data_ok` kapısını geç ve dur.
- `KILITLE <kanal> <ayar>`: `channels/<kanal>.json` kilidini güncellemeye izin veren **tek komuttur**.
- `KONTROL`: Aktif iş için yalnızca kod kapılarını (`audio_verify`, `--canary 2`, `qc_gate`, `social_qc`) çalıştır, `PASS/FAIL` tablosu dön.
- `DURUM`: `studio_status.py` + `state/queue.json` çıktısından en fazla 5 satırlık sade Türkçe özet ver.
- `TEMIZLE`: Geçici önizlemeleri ve açık sekmeleri kapat, `state/queue.json` ve `.active_job.lock` kilidini temizle.

## §3. Önce Kapı, Sonra Render (Fail-Closed Sıra)
Her aşama `stage_gate.py record` ile SHA-256 fişi (`jobs/<id>/receipts/<stage>.json`) almadan sonraki aşamaya geçemez:
1. `data_ok`: resmî el kitabı `jobs/<id>/00-source/handbook.pdf` olarak indirilir; `scripts/fact_check_sis.py` soru, şık, cevap ve açıklamayı 5 ayrı teftişçiye denetletir (`--run-gemini`, `--api`, ücretsiz sohbetlerden `--import`). 5'ten az teftişçi = `FAIL`. Teftişçi cevabı asla elle uydurulmaz.
2. `audio_ok`: Kilitli `channel.tts` sesi + `audio_verify.py`. Azure anahtarı varsa `scripts/tts_azure.py` (resmî ücretsiz katman), yoksa `tts_local.py --allow-unofficial-online` (yalnız taslak).
3. `sample_ok`: En uzun 2 slayt için `render_carousel.mjs --canary 2` (taşma/font sıfır hata). Pass Test kanallarında Remotion şablonu (`templates/pass-test/`) ile en uzun 2 sorudan örnek kare alınır.
4. `rendered` → `qc_passed`: Tam render + `scripts/qc_sis.py <video> --channel ... --out-report ...` (FPS, çözünürlük, LUFS, 3x2 temas). Ardından `scripts/izle_dinle.py` ile yapay zekâ izleyici görüşü alınır; bu görüş sahibinin son izlemesinin yerine geçmez.
5. `uploaded_private`: `yt_upload.py` / `publish_adapter.py` ile yalnızca **`private`** taslak yükleme.

## §4. Git / Dur Matrisi & Yapımcı Dili
- **GO (Sormadan İlerle):** Kuyruk okuma, script/QC/kanarya çalıştırma, teknik hata çözme, `07-publish/` paketleme.
- **STOP (Dur ve tek seferde en fazla 1 net soru / en çok 3 seçenek sun):**
  1. Tek seferlik Google/YouTube girişi, 2FA veya CAPTCHA çıkarsa.
  2. Resmî kaynaklar birbiriyle çelişirse.
  3. Final videoyu `private`'tan `public` (herkese açık) yapma onayı için.
  4. Aynı teknik kapı arka arkaya **2 kez** `FAIL` verirse.
- **Sıfır Geliştirici Jargonu:** Kullanıcıya asla `git`, `Python`, `JSON`, `LUFS`, `ffmpeg`, `exit code`, `CLI`, `PowerShell` gibi teknik terimlerle konuşma; sade yapımcı Türkçesi kullan.

## §5. Kesin Yasaklar ve Kanal Koruması
- **Bulut Sandbox & Chrome Hack Yasağı:** `/home/claude` içine kalıcı betik yazma; YouTube yüklemelerinde Chrome DOM hack / parçalama kullanma (`yt_upload.py` kullan).
- **Kilit & Kural İhlali Yasağı:** `KILITLE` komutu olmadan `channels/*.json` değiştirme; ücretli ses/müzik (**ElevenLabs, Suno, Udio**) kullanma veya önerme (tek istisna: `after-dark` kanalında sahibinin mevcut Suno aboneliği; ticari hakkı olan indirme, yeni ödeme yok); `core/` dosyalarını düzenleme; `git rm` ve `SACMA` karışımı yasak.
- **Yalancı Doğrulama & AI Slop Görsel Yasağı:** Çalıştırmadığın kontrole "tamam" deme; her `PASS` iddiası fiş dosyasına dayanmalıdır. Python PIL veya ham SVG ile profil/banner/kapak çizmek **kesinlikle yasaktır**; kapak, profil ve ana görseller ChatGPT ile üretilir (`gen_image.py` kullanılmaz: çağırdığı model kapatıldı); yazı ve slayt düzeni `channel.visual_brand` kilidine göre kanal şablonuyla basılır. `channel.thumbnail_owner` dış araç ise kapağı kendin çizme.
- **Kanal Disiplini:** Aynı kanala hem Shorts hem uzun atılmaz; tek istisna Pass Test kanalları (uzun videoya bağlı Shorts). Açıklamada tek VSL linki, başlık ≠ kapak kelimeleri, yayın `:15`/`:45` önerisi korunur. Araç 30 sn'den uzun takılırsa 2 satırda bildir.
