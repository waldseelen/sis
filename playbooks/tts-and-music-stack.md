# Ses, Müzik ve Görüntü Araçları (4 kanal)

İlke: önce ücretsiz ve ticari kullanıma açık araç. Yeni ödeme yok. ElevenLabs ve Udio kullanılmaz; Suno yalnız `after-dark` kanalında sahibinin mevcut aboneliğiyle.

## Kanala göre seçim

| Kanal | Anlatım sesi | Müzik | Görüntü |
| :--- | :--- | :--- | :--- |
| `pass-test-us` | Andrew (`en-US-AndrewNeural`), sakin sabit hız | Sözsüz, çok hafif, konuşmanın en az 20 dB altında | `templates/pass-test/` |
| `pass-test-uk` | Sonia (`en-GB-SoniaNeural`), sakin sabit hız | Sözsüz, çok hafif ya da yok | `templates/pass-test/` |
| `sleep` | Ambiyansta yok; hikâyede sakin erkek ses (Kokoro `am_onyx`) | Özgün piyano ve ambient; yağmur ve hışırtı **sesi** yok | Fotogerçekçi, gerçekten hareketli sahne |
| `after-dark` | Yok | Vokalli R&B (`channels/after-dark/MUZIK_TARIFI.md`) | Her Vol. için ayrı gece mekânı |

Geçerli ses ayarı kanal kilidindedir (`channels/<kanal>.json`).

## Anlatım sesi
1. **Azure resmî ücretsiz katmanı** (`scripts/tts_azure.py`): Andrew ve Sonia için ilk tercih. Uzun videolar bununla yapılır. Anahtarlar `AZURE_SPEECH_KEY` ve `AZURE_SPEECH_REGION`.
2. **Edge çevrimiçi ses** (`core/scripts/tts_local.py --allow-unofficial-online`): aynı sesler, resmî olmayan bağlantı. Uzun üretimde yarıda kestiği görüldü; yalnız kısa taslak ve Shorts provası.
3. **Kokoro** (bilgisayarda çalışır, Apache-2.0): uyku hikâyesi ve yedek. Türkçe desteklemez.

Kurallar: klon ses yok; dakikada 120-130 kelime; tek sabit hız; yazı sese göre hizalanır; son karar sahibinin kulağıyla.

## Müzik
1. YouTube Audio Library, Pixabay ve Freesound'da `CC0` olanlar; her parçanın kaynağı ve lisansı işin ses klasöründe kayda geçer.
2. Bilgisayarda üretim (Stable Audio Open, ACE-Step, MusicGen): kullanmadan önce **o sürümün lisansı ticari kullanım için kontrol edilir**; MusicGen'in hazır modeli ticari kullanıma kapalıdır.
3. `after-dark`: mevcut Suno aboneliği, ticari hakkı olan indirme; şarkı başına abonelik kanıtı saklanır.
4. Uzatma: `scripts/meditation_loop.py` parçayı yumuşak geçişle uzatır. Tek bir kısa parçayı saatlerce döndürmek yerine birkaç farklı parça birleştirilir (hem izlenme hem para kazanma için).

## Ses seviyesi
Kanal kilidindeki aralık geçerlidir: Pass Test -16..-14, Cozy Ambience -19..-17, After Dark -15..-13; tepe en çok -1. Yüklemeden önce `scripts/qc_sis.py` ile ölçülür.

## Görsel
Kapak, profil ve ana görseller ChatGPT ile üretilir. Kodla çizilmiş görsel kullanılmaz. Altyazı ve zaman damgası: `core/scripts/transcribe.py`, `core/scripts/caption_and_chapters.py`.
