# After Dark (`after-dark`)

- **Durum:** `active`
- **Format Kilidi:** `long-only`
- **Dil:** İngilizce (`en`)
- **Üretim Modu:** `music-visual` (R&B türünde uzun playlist müzik videoları)
- **Ses Motoru:** `none` (müzik ağırlıklı)
- **Hedef Loudness:** `-15..-13 LUFS`, `<= -1.0 dBTP` | **Video:** `1920x1080`, `30 fps`

## Sınırlar & Doğrulama Kuralları
1. **Müzik & Telif Kilidi:** Yalnızca telifsiz/lisanslı R&B parçaları kullanılır (Suno, Udio yasak); parça geçişleri yumuşak crossfade ile birleştirilir.
2. **Görsel & Anti-AI-Slop:** PIL/ham SVG çizim ve ucuz cyberpunk neon pembe/mor slop yasaktır; 35mm gece editoryal taban görsel `gen_image.py`, tipografi `render_brand_kit.mjs` ile yapılır.
3. **Yayın Kilidi:** Önce `private` taslak yüklenir, `:15`/`:45` yayın zamanlaması ve `notifySubscribers: false` korunur.
