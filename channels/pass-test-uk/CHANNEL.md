# Pass Test UK (`pass-test-uk`)

- **Durum:** `pre-launch`
- **Format Kilidi:** `long-only` + uzun videoya bağlı Shorts
- **Dil:** İngilizce (`en`)
- **Üretim Modu:** `spoken-essay` (Birleşik Krallık yazılı ehliyet sınavı + Life in the UK vatandaşlık/oturum sınavı; ileride İrlanda yazılı ehliyet)
- **Ses Motoru:** `edge` (`en-GB-SoniaNeural`, `speed: 0.94`)
- **Hedef Loudness:** `-16..-14 LUFS`, `<= -1.0 dBTP` | **Video:** `1920x1080`, `30 fps`

## Sınırlar & Doğrulama Kuralları
1. **Resmî Kaynak Kilidi:** Yalnızca güncel GOV.UK DVSA Highway Code, GOV.UK Life in the UK ve (eklendiğinde) RSA Ireland resmî kaynakları kullanılır.
2. **Çoklu AI Teftişi (`data_ok`):** Her soru, şık ve kısa açıklama üretimden önce çoklu model doğrulamasından (`fact_check.py`) geçer.
3. **Görsel & Anti-AI-Slop:** PIL/ham SVG çizim yasaktır; taban görsel ChatGPT (metinsiz), tipografi `render_brand_kit.mjs` / `render_carousel.mjs` (`--canary 2` taşma kapısı) ile üretilir.
4. **Kanal sahibinin kuralları:** Üretimden önce `KURALLAR.md` ve `../ORTAK_KURALLAR.md` okunur. Kapak ve profil görselleri ChatGPT ile üretilir (`thumbnail_owner: external`).
