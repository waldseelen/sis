# Pass Test US (`pass-test-us`)

- **Durum:** `active`
- **Format Kilidi:** `long-only` + uzun videoya bağlı Shorts
- **Dil:** İngilizce (`en`)
- **Üretim Modu:** `spoken-essay` (ABD eyalet yazılı ehliyet sınav soruları — Texas, California, Florida vb.)
- **Ses Motoru:** `edge` (`en-US-AndrewNeural`, `speed: 0.92`)
- **Hedef Loudness:** `-16..-14 LUFS`, `<= -1.0 dBTP` | **Video:** `1920x1080`, `30 fps`

## Sınırlar & Doğrulama Kuralları
1. **Resmî Kaynak Kilidi:** Yalnızca ilgili eyaletin güncel resmî el kitabı (Texas DPS, California DMV, Florida FLHSMV, FHWA MUTCD) kullanılır; ikincil/eski kaynak yasaktır.
2. **Çoklu AI Teftişi (`data_ok`):** Her soru, şık ve kısa açıklama üretimden önce çoklu model doğrulamasından (`fact_check_sis.py`) geçer; çelişkili veya doğrulanamayan soru eklenmez.
3. **Görsel & Anti-AI-Slop:** PIL/ham SVG çizim yasaktır; taban görsel ChatGPT (metinsiz), tipografi `render_brand_kit.mjs` / `render_carousel.mjs` (`--canary 2` taşma kapısı) ile üretilir.
4. **Kanal sahibinin kuralları:** Üretimden önce `KURALLAR.md` ve `../ORTAK_KURALLAR.md` okunur. Kapak ve profil görselleri ChatGPT ile üretilir (`thumbnail_owner: external`).
