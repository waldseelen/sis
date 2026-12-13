# sis — Çok Kanallı YouTube Üretim Stüdyosu

`waldseelen/CONTENTY` çekirdek motoru (`core/` submodule) üzerine kurulu, **4 kanallı**, %100 ücretsiz/yerel odaklı tam otonom YouTube üretim stüdyosu.

> **İçerik üreticisiysen (teknik detaylarla uğraşmak istemiyorsan):** Doğrudan **`BASLA.md`** dosyasını aç — tüm hazır istek örnekleri orada. Ajan tüm teknik işleri arka planda kendisi halleder.

---

## Hızlı Başlangıç (Windows 11 / Linux / macOS)

### 1. Repoyu Çekirdekle Birlikte Klonla
```bash
git clone --recurse-submodules https://github.com/waldseelen/sis.git
cd sis
```

### 2. Ajan Ortamını Bağla (Model İndirmez)
- **Windows (PowerShell):**
  ```powershell
  .\scripts\setup.ps1 -Target all
  ```
- **Linux / macOS:**
  ```bash
  ./scripts/setup.sh all
  ```
Desteklenen ajanlar: **Antigravity**, **Claude Code**, **OpenCode**.

### 3. Çekirdek (`CONTENTY`) Güncellemelerini Al
`CONTENTY` üzerinde yeni skill, plugin, hook veya script güncellendiğinde:
- Windows: `.\scripts\sync_core.ps1`
- Linux/macOS: `./scripts/sync_core.sh`

---

## Kanal Envanteri (`channels/`)

| Klasör | İçerik | Kurallar |
| :--- | :--- | :--- |
| `channels/pass-test-us` | ABD eyalet ehliyet yazılı sınav soruları | `KURALLAR.md` |
| `channels/pass-test-uk` | UK ehliyet yazılı sınavı ve Life in the UK | `KURALLAR.md` |
| `channels/sleep` | Meditasyon, uyku hikâyeleri, ambiyans | `KURALLAR.md` |
| `channels/after-dark` | R&B uzun playlist | `KURALLAR.md` |

Her kanal klasöründe: `KURALLAR.md` (sahibinin kuralları), `IZLENME.md` (izlenme planı), `TASARIM.md` (görüntü reçetesi), `KAYIT.md` (yapılanlar ve dersler).

Ortak kurallar: `channels/ORTAK_KURALLAR.md`

---

## Temel Belgeler
- Kurallar ve kapılar: `CLAUDE.md`
- Mimari ve çekirdek bağı: `ARCHITECTURE.md`
- Teknik sözleşmeler: `SPEC.md`
- İzlenme ve paketleme: `playbooks/growth-and-packaging.md`
- Tekrar etmeyecek hatalar: `playbooks/uretim-dersleri.md`
- Soru videosu şablonu: `templates/pass-test/README.md`
- Rakip analiz & yeniden yazım: `playbooks/competitor-remake.md`
- Ses ve müzik araçları: `playbooks/tts-and-music-stack.md`
