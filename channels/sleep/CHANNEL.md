# Cozy Ambience (`sleep`)

- **Durum:** `planned`
- **Format Kilidi:** `long-only`
- **Dil:** İngilizce (`en`)
- **Üretim Modu:** `silent-meditation-loop` & `spoken-essay` (meditasyon, uyku hikâyeleri ve ambiyans müzikleri)
- **Ses Motoru:** `kokoro` (`am_onyx`, `speed: 0.9`) / sözsüzde `none`
- **Hedef Loudness:** `-19..-17 LUFS`, `<= -1.0 dBTP` | **Video:** `1920x1080`, `30 fps`

## Sınırlar & Doğrulama Kuralları
1. **Ses & Dinleme Konforu:** Ani ses yükselmeleri, sert kesimler ve `-17 LUFS` üstü çıkış yasaktır; uzun ambiyanslar `scripts/meditation_loop.py` ile dikişsiz uzatılır.
2. **Telif Koruması:** Yalnızca CC0 / YouTube Audio Library / telifsiz sesler kullanılır (ElevenLabs, Suno, Udio yasak).
3. **Görsel & Anti-AI-Slop:** PIL/ham SVG çizim, parlak beyaz ekran ve neon yasaktır; loş atmosferik taban görsel ChatGPT, marka kompozisyonu `render_brand_kit.mjs` ile yapılır.
4. **Kanal sahibinin kuralları:** Üretimden önce `KURALLAR.md` ve `../ORTAK_KURALLAR.md` okunur. Kapak ve profil görselleri ChatGPT ile üretilir (`thumbnail_owner: external`).
