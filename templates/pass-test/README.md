# Pass Test video şablonu

Tabela sorularından 16:9 uzun video ve 9:16 Short yapar (Remotion + Python). Sıra sabittir: soru ve şıklar, yanlış şıklar tek tek elenir, doğru cevap en son. "Pick A, B or C" ve geri sayım yoktur; denetim ikisini de yakalar.

## Kurulum (bir kez)
```
npm install
pip install edge-tts faster-whisper imageio-ffmpeg av numpy
```

## Uzun video
```
python build_long.py --content content/long1_v1.json --limit 1 --sample   # hızlı deneme, 1 soru
python build_long.py --content content/long1_v1.json --sample             # ses, zamanlama, denetim, örnek kareler
python build_long.py --content content/long1_v1.json --render-evidence out/long1_v1/render_evidence.json
```
İş klasörüyle çalışırken `--content jobs/<iş>/00-source/content.json --out-dir jobs/<iş>/05-exports` eklenir; iki komutta da aynı olmalıdır.

## Short
```
python make_short.py --id S_Q03 --sample
python make_short.py --id LP01 --content content/long1_v1.json --hook "Kısa, yeni bir kanca" --sample
python make_short.py --id S_Q03 --render-evidence out/short_S_Q03/render_evidence.json
```

## Render kapısı
İlk komut `render_evidence.json` fişini yazar: ölçümler dolu, inceleme kapıları kapalıdır. İçerik, görüntü, şablon ve ses gerçekten incelendikten sonra ilgili kapıya `"passed": true` ve `"evidence"` yazılır. Dosyalardan biri değişirse fiş geçersiz olur. Fişteki `visual_spec` kanalın `KURALLAR.md` dosyasıdır (`PT_VISUAL_SPEC` ile değişir).

## Girdi: soru dosyası
Örnek: `content/long1_v1.json`. Yalnız biçim örneğidir: 30 sorusunun 25'i yayınlanmış videodan gelir, yeni video olarak yayınlanmaz. Üstte `title`, `intro_hook` (en çok 5 sn), `outro_title`, `outro_subtitle`; `questions` içinde `id`, `difficulty` (3 en zor, önce gelir), `options` (`letter`, `text`, `sign`), `correct`, `explainText`, `answerExplain`.

Soru bankasından (`channels/<kanal>/sorular/*.json`) elle aktarım:

| Banka | Şablon |
| :-- | :-- |
| `options[0..2]` | `options` A, B, C |
| `option_signs[i]`, `\|` sonrasındaki ad | `options[i].sign` |
| `answer_index` 0, 1, 2 | `correct` A, B, C |
| `wrong_reasons` | `explainText`: "Not A. ... Not C. ..." (her yanlış şık bir kez) |
| `explanation` | `answerExplain` |
| `source` | `basis` |

Yalnız 3 şıklı ve tabelası `src/questionModel.ts` içindeki `SignId` listesinde olan sorular uyar.

## Çıktı
`out/<ad>/`: `final.mp4` ya da `short.mp4`, `chapters.txt` (uzun), `ornek_kareler/`, `word_sync.json`, denetim sonucu. `out/`, `work/`, `public/voice/`, `node_modules/` depoya girmez.

## Bilinen sınırlar
- Ücretsiz edge-tts uzun yapımda sık sık reddeder. Hazır parçalar saklanır, aynı komut kaldığı yerden sürer. Kalıcı çözüm Azure'un ücretsiz katmanı: `AZURE_SPEECH_KEY` ve `AZURE_SPEECH_REGION` tanımlanınca `scripts/tts_azure.py` kendiliğinden kullanılır.
- Onaylı ses (Andrew, -%8) dakikada yaklaşık 150 sözcük okuyor; `voice_config.json` sınırı 120-130. Hız ya da sınır yeniden onaylanmadan render kapısı açılmaz.
- `road_closed`, `emergency_vehicle`, `lane_ends_merge_left` için resmî FHWA görseli yok; çizimle gösterilir, program uyarır. Short S_Q02, S_Q14, S_Q23 etkilenir.
- Uzun videoda cevabın açıklaması söylenir ama alt şeritte yazmaz (onaylı tasarım böyle). Shorts'ta müzik yok.
- Kapak bu şablonda yapılmaz.

## Tasarım önerisi (onaylanmadı)
`src/mock_calm.tsx` daha sakin bir görünüm önerisidir; hiçbir video kullanmaz.
`npx remotion still src/mock_calm.tsx CalmUS out/oneri.png --frame=1`

Denetim: `npm run typecheck`, `npm run check`. Remotion 3 kişiye kadar ücretsizdir; büyüyünce lisansa bakılır.
