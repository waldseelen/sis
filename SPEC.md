# SPEC.md — `sis` Üretim Sözleşmesi ve Kanal Şemaları

## 1. Kanal Profili Sözleşmesi (`channels/<slug>/CHANNEL.md`)

Her kanal klasörü şu zorunlu alanları tanımlayan bir `CHANNEL.md` ve ham/çıktı medyanın git dışında tutulacağı `episodes/` klasörünü içerir:

| Alan | Değerler / Format | Açıklama |
| :--- | :--- | :--- |
| **Kanal ID & Durum** | `pass-test-us \| pass-test-uk \| sleep \| after-dark` / `active \| pre-launch \| planned` | Mevcut açılış ve yayın durumu |
| **Format Kilidi** | `long-only \| shorts-only` | Aynı kanala karışık format yasağı |
| **Dil & Hedef Pazar** | `en`, `tr`, `en+multilang-srt` | Ana ses ve altyazı hedefi |
| **Üretim Modu** | `spoken-essay \| silent-meditation-loop \| music-visual \| storytelling` | Kullanılacak boru hattı |
| **Ses Motoru** | `kokoro-82m \| edge-tts \| chatterbox \| none` | Varsayılan TTS katmanı |
| **Müzik / Ses Kaynağı** | `yt-audio-library \| cc0-stems \| stable-audio \| ace-step \| none` | Telifsiz müzik kaynağı |
| **Hedef Loudness** | `-14 LUFS` (konuşmalı) / `-18 LUFS` (meditasyon) | True peak tavanı `<= -1.0 dBTP` |

---

## 2. `sleep` Kanalı Sözsüz Üretim Sözleşmesi

Kanal kuralları: `channels/sleep/KURALLAR.md`

### Sözsüz uyku videosu (`silent-meditation-loop`, 1–3 saatle başla)
1. **Girdi:** en az 1 hareketli sahne dosyası ve **birden çok** farklı parça. Durağan görsel ve tek kısa parçanın saatlerce dönmesi kanal kuralına aykırıdır.
2. **Sözsüz Kural:** konuşma, altyazı ve sert kesme yoktur.
3. **Üretim (`scripts/meditation_loop.py`):** parçalar aynı ses seviyesine getirilir, yumuşak geçişle birleştirilir, gerekirse liste baştan döner; sonuç `-18 LUFS` / `-1.0 dBTP`.
4. **Doğrulama:** `scripts/qc_sis.py`, hedef süre (`±2 sn`) ve bütün geçişlerin kulakla dinlenmesi.

---

## 3. `scripts/meditation_loop.py` CLI Sözleşmesi

```text
python scripts/meditation_loop.py \
  --audio <parca1.wav> [<parca2.wav> ...] \
  --video <sahne.mp4> \
  --hours <1..8> | --seconds N | --once \
  --output <out.mp4> \
  [--crossfade 4.0] [--lufs -18] [--fps 30] [--width 1920 --height 1080] \
  [--min-unique-share 0.25] [--dry-run]
```
- `--once`: liste bir kez çalar, tekrar yok (After Dark için: `--once --crossfade 1.5 --lufs -14`).
- Farklı müzik videonun `%25`'inden azsa iş reddedilir (`TOO_REPETITIVE`); durağan görsel de reddedilir (`STILL_IMAGE`). `--allow-repeat` ve `--allow-still` yalnız taslak içindir.
- `--dry-run`: üretmeden süreyi, farklı müzik payını ve komutları gösterir. Kaynak dosyaların üzerine yazmaz.

---

## 4. Kurulum, Senkronizasyon ve Çoklu Kanal Durum Sözleşmesi

- `setup.sh` / `setup.ps1` **idempotent**tir; model veya ağır pip paketi otomatik indirmez (yalnızca ajan bağlantılarını ve dizin kontrollerini yapar).
- `sync_core.sh` / `sync_core.ps1`, `core/` alt modülünü `origin/main` ucuna çeker (`git submodule update --remote --merge core`).
- `python3 scripts/studio_status.py [--json]`: 4 kanalın `CHANNEL.md` meta verilerini ve bölüm sayılarını okuyarak ajanın operatöre sade Türkçe durum özeti sunmasını sağlar.
- **Operatör Deneyimi Sözleşmesi:** Ajan geliştirici dili kullanmaz; tüm teknik adımları, dosya/klasör açmayı ve yerel kurulumları arka planda otonom yürütür (`CLAUDE.md` §1 ve `.agents/rules/sis-producer.md`).
