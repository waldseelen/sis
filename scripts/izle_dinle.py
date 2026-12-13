#!/usr/bin/env python3
"""Videodan kisa bir kesiti yapay zekaya izletir ve dinletir: izleyici olarak nerede cikardi, ne rahatsiz etti?

Yapay zeka gorusu kanal sahibinin son izlemesinin yerine GECMEZ; yalniz erken uyaridir.

  python scripts/izle_dinle.py video.mp4 --channel pass-test-us
  python scripts/izle_dinle.py video.mp4 --channel pass-test-us --length 40 --points 0,300,600

Gereken: GEMINI_API_KEY (ortam degiskeni) ve ffmpeg. Google'a yalniz kucultulmus kesit gider; dosya adi, klasor ve
video bilgileri gitmez. Ucretsiz katmanda Google gonderilen icerigi urununu gelistirmek icin kullanabilir.
Cikti klasoru (varsayilan analiz/<dosya adi>/izleyici/): ham_yanit_<sn>.json ve ozet.txt
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 14_000_000           # the request limit is 20 MB and base64 adds a third
ATTEMPTS, WAITS = 3, (15, 45)    # for a busy service only
BUSY = {429, 500, 503, 504}
BANNED = {
    "pass-test-us": ["Pick A, B or C (or any similar call to pick an answer)", "a countdown, spoken or shown as numbers or a shrinking time bar"],
    "pass-test-uk": ["Pick A, B or C (or any similar call to pick an answer)", "a countdown, spoken or shown as numbers or a shrinking time bar"],
}
WARNING = "Bu bir yapay zeka gorusudur, yanilabilir. Kanal sahibinin son izlemesinin yerine gecmez."
FIELDS = {
    "cikar_miydin": "would you leave, and at which second (say why)",
    "kanca": "does the first moment make you stay",
    "duyulan_sozler": "the first sentence you hear, word for word in its own language",
    "ses": "voice: gender, accent, natural or robotic, speed, clarity",
    "senkron": "do the screen text and the voice match; give the seconds where they do not",
    "okunabilirlik": "can everything be read on a phone",
    "sessizlik": "silent waits longer than one second, with their seconds",
    "yasakli_ifadeler": "for each banned item: VAR or YOK, with the second",
    "muzik": "is there music, and does it disturb the voice",
    "en_buyuk_3_sorun": "list of the three biggest reasons to leave, each with its second",
}


def find_ffmpeg() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def excerpt(ffmpeg: str, video: Path, start: float, length: float) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        clip = Path(tmp) / "kesit.mp4"
        run = subprocess.run(
            [ffmpeg, "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(video), "-map", "0:v:0", "-map", "0:a:0?",
             "-map_metadata", "-1", "-map_chapters", "-1", "-vf", "scale=-2:'min(480,ih)',fps=10", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ac", "1", str(clip)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if run.returncode != 0 or not clip.is_file() or clip.stat().st_size < 2000:
            raise RuntimeError(f"{start:.0f}. saniyeden kesit alinamadi (video daha kisa olabilir)")
        if clip.stat().st_size > MAX_BYTES:
            raise RuntimeError("kesit cok buyuk; --length degerini kucultun")
        return clip.read_bytes()


def build_prompt(start: float, length: float, banned: list[str]) -> str:
    place = "the opening" if start == 0 else "a part from the middle"
    rules = "; ".join(f"({i}) {b}" for i, b in enumerate(banned, 1)) or "none"
    fields = "\n".join(f'- "{k}": {v}' for k, v in FIELDS.items())
    return (f"You are an ordinary YouTube viewer, not a colleague of the maker. Watch AND listen to this excerpt: {place} of a "
            f"longer video, {length:.0f} seconds or less. The sudden end is only the cut of the excerpt, and the low resolution "
            "comes from the excerpt too: ignore both. Be honest and concrete; report only what you really see and hear, and write "
            "'emin degilim' when unsure. Seconds count from the start of the excerpt.\n"
            f"Items banned on this channel: {rules}.\n"
            f"Answer in simple Turkish as one JSON object with exactly these keys, short values:\n{fields}")


def ask_gemini(key: str, clip: bytes, prompt: str) -> dict:
    model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(clip).decode()}},
                                    {"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for k in range(ATTEMPTS):
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code not in BUSY:
                detail = exc.read().decode("utf-8", "replace")[:300].replace(key, "***")
                raise RuntimeError(f"servis istegi reddetti ({exc.code}): {detail}") from None
            problem = f"servis mesgul ({exc.code})"
        except (urllib.error.URLError, TimeoutError) as exc:
            problem = f"baglanti sorunu ({type(exc).__name__})"
        if k < ATTEMPTS - 1:
            print(f"{problem}; {WAITS[k]} sn sonra yeniden denenecek", file=sys.stderr)
            time.sleep(WAITS[k])
    raise RuntimeError(f"{problem}, {ATTEMPTS} deneme yapildi; daha sonra yeniden calistirin")


def as_text(value) -> str:
    if isinstance(value, dict):
        return "; ".join(f"{k}: {as_text(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " | ".join(as_text(v) for v in value)
    return str(value)


def summarize(reply: dict) -> str:
    parts = ((reply.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError("servis bos yanit verdi (ham yanit kaydedildi)")
    try:
        data = json.loads(text)
        data = data[0] if isinstance(data, list) else data
        return "\n".join(f"- {k.replace('_', ' ')}: {as_text(data.get(k, 'yanit yok'))}" for k in FIELDS)
    except (ValueError, AttributeError, IndexError):
        return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--channel", default="", help="kanal adi; o kanalin yasakli ifadeleri sorulur")
    ap.add_argument("--start", type=float, default=0.0, help="baslangic saniyesi")
    ap.add_argument("--length", type=float, default=90.0, help="her kesitin suresi (sn)")
    ap.add_argument("--points", help="birden cok baslangic saniyesi, or. 0,300,600 (her biri ayri istek)")
    ap.add_argument("--banned", action="append", default=[], help="ek yasakli ifade (birden cok kez yazilabilir)")
    ap.add_argument("--out-dir", type=Path, help="varsayilan: analiz/<dosya adi>/izleyici/")
    a = ap.parse_args()
    key, ffmpeg = os.environ.get("GEMINI_API_KEY"), find_ffmpeg()
    if not a.video.is_file() or not key or not ffmpeg:
        missing = "dosya yok" if not a.video.is_file() else "GEMINI_API_KEY tanimli degil" if not key else "ffmpeg bulunamadi"
        print(f"HATA: {missing}", file=sys.stderr)
        return 2
    try:
        points = [float(x) for x in a.points.split(",")] if a.points else [a.start]
    except ValueError:
        ap.error("--points virgulle ayrilmis saniyeler olmali, or. 0,300,600")
    if a.length <= 0 or min(points) < 0:
        ap.error("sureler sifirdan buyuk olmali")
    out = a.out_dir or ROOT / "analiz" / a.video.stem / "izleyici"
    out.mkdir(parents=True, exist_ok=True)
    banned = BANNED.get(a.channel, []) + a.banned
    report, failed = [f"IZLEYICI GORUSU: {a.video.name}", WARNING], 0
    for start in points:
        report += ["", f"## {start:.0f}. saniyeden {a.length:.0f} sn (asagidaki saniyeler kesitin basindan sayilir)"]
        try:
            reply = ask_gemini(key, excerpt(ffmpeg, a.video, start, a.length), build_prompt(start, a.length, banned))
            (out / f"ham_yanit_{start:.0f}.json").write_text(json.dumps(reply, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            report += [f"(model: {reply.get('modelVersion', '?')})", summarize(reply)]
        except RuntimeError as exc:
            failed += 1
            report.append(f"YAPILAMADI: {exc}")
    text = "\n".join(report) + "\n"
    (out / "ozet.txt").write_text(text, encoding="utf-8")
    print(text + f"Klasor: {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
