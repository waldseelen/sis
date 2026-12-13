#!/usr/bin/env python3
"""Bir videonun temposunu olcer: kesmeler, hareket, parlaklik, ses yuksekligi, sessizlikler, muzik temposu.

Rakip videoyu ya da kendi videomuzu ayni olcuyle tartmak icindir. Yalniz yerel dosya okur, internete cikmaz.

  python scripts/rakip_analiz.py video.mp4
  python scripts/rakip_analiz.py video.mp4 --start 60 --length 120 --out-dir analiz/deneme

Cikti klasoru (varsayilan analiz/<dosya adi>/): tempo.csv, kesmeler.csv, kareler_*.jpg, ozet.json, ozet.txt
Gerekenler: opencv-python ve numpy (goruntu), ffmpeg (ses), librosa (muzik). Eksik olanin bolumu atlanir ve yazilir.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_FPS = 10          # frames measured per second of video
CUT_MIN_GAP = 0.3        # two cuts closer than this count as one
CHANGE_DIFF = 0.15       # mean grey change (0-255) from which something visibly happens; one new word is about 0.2
SILENCE_DB, SILENCE_SECONDS = -45, 1.0
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def find_ffmpeg() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


# ---------------------------------------------------------------- picture

def measure_pacing(cv2, np, video: Path, start: float, length: float | None) -> tuple[list[dict], dict]:
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or not fps:
        raise ValueError("video acilamadi")
    size = [int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))]
    first = int(round(start * fps))
    last = first + int(round(length * fps)) if length else None
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    step = max(1, round(fps / SAMPLE_FPS))
    yy, xx = np.mgrid[0:90, 0:160]
    rows, prev, prev_hist, i = [], None, None, first
    while (last is None or i < last) and cap.grab():
        if (i - first) % step == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
            small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
            grey = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            hist = cv2.calcHist([grey], [0], None, [32], [0, 256])
            hist = hist / hist.sum()
            row = {"t": round(i / fps, 2), "diff": 0.0, "hist_diff": 0.0, "dx": 0.0, "dy": 0.0, "zoom": 0.0, "motion": 0.0}
            if prev is not None:
                flow = cv2.calcOpticalFlowFarneback(prev, grey, None, 0.5, 2, 15, 2, 5, 1.1, 0)
                fx, fy = flow[..., 0], flow[..., 1]
                row.update(
                    diff=round(float(np.mean(cv2.absdiff(grey, prev))), 2),
                    hist_diff=round(float(np.abs(hist - prev_hist).sum()), 3),
                    dx=round(float(fx.mean()), 3), dy=round(float(fy.mean()), 3),
                    zoom=round(float(((xx - 80) * fx + (yy - 45) * fy).mean() / 80), 4),    # > 0: zoom in
                    motion=round(float(np.hypot(fx, fy).mean()), 3),
                )
            row["brightness"] = round(float(grey.mean()), 1)
            row["saturation"] = round(float(cv2.cvtColor(small, cv2.COLOR_BGR2HSV)[..., 1].mean()), 1)
            rows.append(row)
            prev, prev_hist = grey, hist
        i += 1
    cap.release()
    if len(rows) < 2:
        raise ValueError("secilen aralikta goruntu yok")
    return rows, {"fps": round(fps, 3), "boyut": size}


def find_cuts(np, rows: list[dict]) -> list[dict]:
    """A cut is a sudden change of the whole picture, well above the changes around it."""
    diffs = np.array([r["diff"] for r in rows])
    cuts: list[dict] = []
    for i in range(1, len(rows)):
        around = np.concatenate([diffs[max(1, i - 5):i], diffs[i + 1:i + 6]])
        usual = float(np.median(around)) if around.size else 0.0
        r = rows[i]
        sudden = r["diff"] > 12 and r["diff"] > 4 * usual
        if sudden and (r["hist_diff"] > 0.1 or r["diff"] > 30):
            if cuts and r["t"] - cuts[-1]["t"] < CUT_MIN_GAP:
                continue
            cuts.append({"t": r["t"], "diff": r["diff"], "hist_diff": r["hist_diff"]})
    return cuts


def longest_still(rows: list[dict]) -> tuple[float, float]:
    """(start, seconds) of the longest stretch in which nothing visible happens."""
    best, begin = (rows[0]["t"], 0.0), rows[0]["t"]
    for r in rows[1:]:
        if r["diff"] >= CHANGE_DIFF:
            begin = r["t"]
        elif r["t"] - begin > best[1]:
            best = (begin, round(r["t"] - begin, 2))
    return best


def contact_sheets(cv2, np, video: Path, out: Path, start: float, end: float, cuts: list[dict]) -> list[str]:
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)

    def cell(t: float):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
        ok, frame = cap.read()
        img = np.zeros((108, 192, 3), np.uint8)
        if ok:
            h, w = frame.shape[:2]
            k = min(192 / w, 108 / h)
            small = cv2.resize(frame, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA)
            y, x = (108 - small.shape[0]) // 2, (192 - small.shape[1]) // 2
            img[y:y + small.shape[0], x:x + small.shape[1]] = small
        cv2.putText(img, f"{t:.1f}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
        return img

    step = (end - start) / 60
    plans = {
        "kareler_ilk5sn.jpg": [start + k * 0.1 for k in range(50)],
        "kareler_5-30sn.jpg": [start + 5 + k * 0.5 for k in range(50)],
        "kareler_kesmeler.jpg": [c["t"] + d for c in cuts[:10] for d in (-0.2, -0.1, 0.0, 0.1, 0.2)],
        "kareler_tumu.jpg": [start + (k + 0.5) * step for k in range(60)],
    }
    made = []
    for name, times in plans.items():
        cells = [cell(t) for t in times if start <= t < end]
        if not cells:
            continue
        cells += [np.zeros((108, 192, 3), np.uint8)] * (-len(cells) % 10)
        sheet = np.vstack([np.hstack(cells[k:k + 10]) for k in range(0, len(cells), 10)])
        # imencode + write_bytes: cv2.imwrite fails on Windows paths with Turkish letters
        (out / name).write_bytes(cv2.imencode(".jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes())
        made.append(name)
    cap.release()
    return made


# ---------------------------------------------------------------- sound

def measure_sound(ffmpeg: str, video: Path, start: float, length: float | None) -> dict | None:
    """Loudness and silences. None when the file has no sound."""
    cut = ["-ss", str(start)] + (["-t", str(length)] if length else [])
    run = subprocess.run([ffmpeg, "-hide_banner", "-nostats", *cut, "-i", str(video), "-vn", "-af",
                          f"silencedetect=n={SILENCE_DB}dB:d={SILENCE_SECONDS},ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    summary = run.stderr[run.stderr.rfind("Summary:"):] if "Summary:" in run.stderr else ""
    if not summary:
        return None

    def value(pattern: str) -> float | None:
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None

    silences = [{"bas": round(start + float(e) - float(d), 2), "sure": round(float(d), 2)}
                for e, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", run.stderr)]
    return {"ses_lufs": value(r"I:\s+(-?[\d.]+) LUFS"), "ses_araligi_lu": value(r"LRA:\s+(-?[\d.]+) LU"),
            "tepe_dbtp": value(r"Peak:\s+(-?[\d.]+) dBFS"), "sessizlikler": silences}


def measure_music(librosa, np, ffmpeg: str, video: Path, start: float, seconds: float) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        subprocess.run([ffmpeg, "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", str(video), "-vn",
                        "-ac", "2", "-ar", "22050", str(wav)], check=True, capture_output=True)
        y, sr = librosa.load(str(wav), sr=None, mono=False)
    mono = librosa.to_mono(y)
    minutes = len(mono) / sr / 60
    tempo, _ = librosa.beat.beat_track(y=mono, sr=sr)
    strength = librosa.onset.onset_strength(y=mono, sr=sr)
    onsets = librosa.util.peak_pick(strength, pre_max=3, post_max=3, pre_avg=5, post_avg=5, delta=0.5, wait=10)
    chroma = librosa.feature.chroma_cqt(y=mono, sr=sr).mean(axis=1)
    power = np.abs(librosa.stft(mono, n_fft=4096)) ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)
    bands = {"alt_60": (0, 60), "bas_60_250": (60, 250), "orta_250_1k": (250, 1000), "1k_4k": (1000, 4000), "ust_4k": (4000, 11026)}
    mid, side = (y[0] + y[1]) / 2, (y[0] - y[1]) / 2
    return {
        "tempo_bpm_tahmini": round(float(np.atleast_1d(tempo)[0]), 1),
        "vurus_dakikada": round(len(onsets) / minutes, 1),
        "one_cikan_notalar": [NOTES[k] for k in np.argsort(chroma)[::-1][:4]],
        "bant_paylari": {k: round(float(power[(freqs >= a) & (freqs < b)].sum() / (power.sum() + 1e-12)), 3) for k, (a, b) in bands.items()},
        "parlaklik_hz": round(float(librosa.feature.spectral_centroid(y=mono, sr=sr).mean())),
        "stereo_genislik": round(float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9)), 3),
        "olculen_dakika": round(minutes, 1),
    }


# ---------------------------------------------------------------- main

def summary_text(r: dict) -> str:
    lines = [f"Video: {r['dosya']} ({r['aralik_sn'][0]:.0f}. saniyeden, {r['sure_sn']:.0f} sn)" if r.get("sure_sn") else f"Video: {r['dosya']}"]
    g, s, m = r.get("goruntu"), r.get("ses"), r.get("muzik")
    if g:
        lines += [
            f"- Kesme: {g['kesme_sayisi']}; ortalama plan {g['ortalama_plan_sn']} sn; ilk 30 saniyede {g['ilk30_kesme']} kesme.",
            f"- Ekranda gorunur degisiklik: dakikada {g['degisim_dakikada']}.",
            f"- En uzun hareketsiz bolum: {g['en_uzun_hareketsiz']['sure']} sn ({g['en_uzun_hareketsiz']['bas']}. saniyede).",
            f"- Hareket ortalamasi {g['hareket']}, parlaklik {g['parlaklik']} / 255, renk doygunlugu {g['doygunluk']} / 255.",
        ]
    if s:
        quiet = s["sessizlikler"]
        lines.append(f"- Ses yuksekligi {s['ses_lufs']} LUFS (YouTube hedefi -14 civari), tepe {s['tepe_dbtp']} dBTP.")
        lines.append(f"- 1 saniyeden uzun sessizlik: {len(quiet)}" + (f", en uzunu {max(q['sure'] for q in quiet)} sn." if quiet else "."))
    if m:
        lines.append(f"- Muzik temposu yaklasik {m['tempo_bpm_tahmini']} (konusma varsa guvenilir degildir).")
    lines += [f"- ATLANDI: {x}" for x in r["atlananlar"]]
    lines.append("Bu bir olcumdur; videonun iyi olup olmadigini soylemez.")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--out-dir", type=Path, help="varsayilan: analiz/<dosya adi>/")
    ap.add_argument("--start", type=float, default=0.0, help="baslangic saniyesi")
    ap.add_argument("--length", type=float, help="olculecek sure (sn); varsayilan sonuna kadar")
    ap.add_argument("--music-minutes", type=float, default=10.0, help="muzik olcumu icin en cok kac dakika okunsun")
    a = ap.parse_args()
    if not a.video.is_file():
        print(f"HATA: dosya yok: {a.video}", file=sys.stderr)
        return 2
    out = a.out_dir or ROOT / "analiz" / a.video.stem
    out.mkdir(parents=True, exist_ok=True)
    result: dict = {"dosya": a.video.name, "aralik_sn": [a.start, None], "atlananlar": []}
    skipped = result["atlananlar"]

    cv2 = np = None
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        skipped.append(f"goruntu olcumu ve kare sayfalari ({exc.name} kurulu degil)")
    if cv2 is not None and np is not None:
        try:
            rows, info = measure_pacing(cv2, np, a.video, a.start, a.length)
            cuts = find_cuts(np, rows)
            end = rows[-1]["t"] + 1 / SAMPLE_FPS
            seconds = end - a.start
            with (out / "tempo.csv").open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, rows[0].keys())
                w.writeheader()
                w.writerows(rows)
            with (out / "kesmeler.csv").open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, ["t", "diff", "hist_diff"])
                w.writeheader()
                w.writerows(cuts)
            still = longest_still(rows)
            changes = sum(r["diff"] >= CHANGE_DIFF for r in rows)
            result.update(aralik_sn=[a.start, round(end, 2)], sure_sn=round(seconds, 2))
            result["goruntu"] = {
                **info, "kesme_sayisi": len(cuts), "ortalama_plan_sn": round(seconds / (len(cuts) + 1), 2),
                "ilk30_kesme": sum(c["t"] - a.start <= 30 for c in cuts),
                "degisim_dakikada": round(changes / seconds * 60, 1),
                "en_uzun_hareketsiz": {"bas": still[0], "sure": still[1]},
                "hareket": round(float(np.mean([r["motion"] for r in rows])), 3),
                "parlaklik": round(float(np.mean([r["brightness"] for r in rows])), 1),
                "doygunluk": round(float(np.mean([r["saturation"] for r in rows])), 1),
            }
            result["kare_sayfalari"] = contact_sheets(cv2, np, a.video, out, a.start, end, cuts)
        except (ValueError, cv2.error) as exc:
            skipped.append(f"goruntu olcumu ({exc})")

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        skipped.append("ses ve muzik olcumu (ffmpeg bulunamadi)")
    else:
        sound = measure_sound(ffmpeg, a.video, a.start, a.length)
        if sound is None:
            skipped.append("ses ve muzik olcumu (dosyada ses yok ya da okunamadi)")
        else:
            result["ses"] = sound
            try:
                import librosa
                import numpy as np
                seconds = min(a.length or 1e9, a.music_minutes * 60)
                result["muzik"] = measure_music(librosa, np, ffmpeg, a.video, a.start, seconds)
            except ImportError as exc:
                skipped.append(f"muzik temposu ({exc.name} kurulu degil)")
            except Exception as exc:  # noqa: BLE001 - an optional part must not lose the rest of the report
                skipped.append(f"muzik temposu ({type(exc).__name__}: {str(exc)[:120]})")

    (out / "ozet.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    text = summary_text(result)
    (out / "ozet.txt").write_text(text, encoding="utf-8")
    print(text + f"Klasor: {out}")
    return 0 if "goruntu" in result or "ses" in result else 1


if __name__ == "__main__":
    raise SystemExit(main())
