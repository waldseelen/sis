#!/usr/bin/env python3
"""Channel-aware quality gate: core qc_gate.py plus a freeze check with a per-channel limit.

core fails every freeze of 2 s or more, which rejects any quiz card that stays up while it is read.
This runs core with its visual scan off and applies black/freeze detection with a longer limit.

  python scripts/qc_sis.py final.mp4 --channel channels/pass-test-us.json --out-report qc_video.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# seconds a picture may stay unchanged, and how small a change still counts as motion
LIMITS = {
    "pass-test-us": (8.0, 0.003),
    "pass-test-uk": (8.0, 0.003),
    "sleep": (10.0, 0.0005),
    "after-dark": (10.0, 0.0005),
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--channel", type=Path, required=True)
    ap.add_argument("--out-report", type=Path)
    ap.add_argument("--contact-sheet", type=Path)
    a = ap.parse_args()
    channel = json.loads(a.channel.read_text(encoding="utf-8-sig"))
    max_hold, noise = LIMITS[channel["channel_id"]]
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("FAIL: ffmpeg bulunamadi", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        core_report = Path(tmp) / "core.json"
        cmd = [sys.executable, str(ROOT / "core" / "scripts" / "qc_gate.py"), str(a.video), "--channel", str(a.channel),
               "--skip-visual-scan", "--out-report", str(core_report)]
        if a.contact_sheet:
            cmd += ["--contact-sheet", str(a.contact_sheet)]
        run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not core_report.is_file():
            print(run.stdout + run.stderr, file=sys.stderr)
            return 2
        report = json.loads(core_report.read_text(encoding="utf-8"))

    scan = subprocess.run(
        [ffmpeg, "-nostats", "-i", str(a.video), "-vf", f"blackdetect=d=0.5:pix_th=0.10,freezedetect=n={noise}:d={max_hold}",
         "-an", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if scan.returncode != 0:
        print(scan.stderr[-600:], file=sys.stderr)
        return 2
    freezes = [float(x) for x in re.findall(r"freeze_start:\s*([-\d.]+)", scan.stderr)]
    blacks = [float(x) for x in re.findall(r"black_start:([-\d.]+)", scan.stderr)]
    if freezes:
        report["failures"].append(f"[FREEZE_FRAMES] {len(freezes)} sahne {max_hold}s'den uzun durdu: {freezes[:5]}")
    if blacks:
        report["failures"].append(f"[BLACK_SEGMENTS] {blacks[:5]}")
    report.update(freeze_starts=freezes, black_segments=blacks, max_hold_seconds=max_hold, passed=not report["failures"])
    if a.out_report:
        a.out_report.parent.mkdir(parents=True, exist_ok=True)
        a.out_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[QC {'PASS' if report['passed'] else 'FAIL'}] {a.video}")
    for f in report["failures"]:
        print("  " + f)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
