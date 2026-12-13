#!/usr/bin/env python3
"""Official Azure AI Speech voices (free F0 tier) with the same manifest layout as core/scripts/tts_local.py.

Needs AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in the environment (never in the repo).

  python scripts/tts_azure.py segments.json --channel channels/pass-test-us.json --outdir 04-audio/tts
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core" / "scripts"))
from tts_local import _load_segments, _wav_info  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--channel", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, required=True)
    a = ap.parse_args()
    key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
    if not key or not region:
        print("FAIL: AZURE_SPEECH_KEY ve AZURE_SPEECH_REGION tanimli degil", file=sys.stderr)
        return 2
    tts = json.loads(a.channel.read_text(encoding="utf-8-sig"))["tts"]
    voice, speed = tts["voice"], float(tts["speed"])
    lang = "-".join(voice.split("-")[:2])
    a.outdir.mkdir(parents=True, exist_ok=True)
    segments, cursor, rate = [], 0.0, 24000
    for seg in _load_segments(a.input):
        ssml = (f"<speak version='1.0' xml:lang='{lang}'><voice name='{voice}'>"
                f"<prosody rate='{round((speed - 1) * 100):+d}%'>{escape(seg['text'])}</prosody></voice></speak>")
        req = urllib.request.Request(
            f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=ssml.encode("utf-8"),
            headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm", "User-Agent": "studio-tts"},
        )
        safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in seg["id"])
        out = a.outdir / f"{safe}.wav"
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                out.write_bytes(resp.read())
        except (urllib.error.URLError, OSError) as exc:
            print(f"FAIL: Azure istegi basarisiz: {exc}", file=sys.stderr)
            return 2
        dur, rate = _wav_info(out)
        segments.append({"id": safe, "file": out.name, "start": round(cursor, 3), "end": round(cursor + dur, 3),
                         "duration": dur, "text": seg["text"]})
        cursor += dur
    manifest = {"backend": "azure", "lang": lang[:2], "voice": voice, "speed": speed, "dry_run": False,
                "sample_rate": rate, "duration": round(cursor, 3), "warnings": [], "segments": segments}
    (a.outdir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(segments)} parca, {manifest['duration']}s, ses: {voice}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
