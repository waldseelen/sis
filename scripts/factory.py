#!/usr/bin/env python3
"""factory.py — Unified operator orchestrator for the sis multi-channel factory."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "state" / "queue.json"
LOCK_PATH = ROOT / "state" / ".active_job.lock"
EVENTS_PATH = ROOT / "logs" / "events.jsonl"
STAGE_FLOW = ("draft", "data_ok", "audio_ok", "sample_ok", "rendered", "qc_passed", "uploaded_private", "done")


def _engine_scripts() -> Path:
    core_dir = ROOT / "core" / "scripts"
    if (core_dir / "stage_gate.py").is_file():
        return core_dir
    sib_dir = ROOT.parent / "CONTENTY" / "scripts"
    if (sib_dir / "stage_gate.py").is_file():
        return sib_dir
    raise FileNotFoundError("CONTENTY scripts not found in core/scripts or ../CONTENTY/scripts")


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_queue() -> dict:
    if not QUEUE_PATH.is_file():
        return {"schema_version": "1.0.0", "jobs": []}
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8-sig"))


def _save_queue(data: dict) -> None:
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _log_event(event: str, details: dict) -> None:
    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": _now_iso(), "event": event, **details}
    with EVENTS_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", text.strip()).strip("-").lower()
    return s or "job"


def cmd_status(args: argparse.Namespace) -> int:
    q = _load_queue()
    jobs = q.get("jobs", [])
    ch_locks = sorted(p.stem for p in (ROOT / "channels").glob("*.json"))
    active_lock = LOCK_PATH.read_text(encoding="utf-8").strip() if LOCK_PATH.is_file() else None
    pending = [j for j in jobs if j.get("status") != "done"]
    payload = {
        "channels_locked": ch_locks,
        "total_jobs": len(jobs),
        "pending_jobs": len(pending),
        "active_lock": active_lock,
        "top_jobs": pending[:3],
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    print(f"Kanallar ({len(ch_locks)} kilitli): {', '.join(ch_locks) or '-'}")
    print(f"Kuyruk: {len(pending)} bekleyen / {len(jobs)} toplam | Kilit: {active_lock or 'yok'}")
    for j in pending[:3]:
        print(f"  - [{j.get('priority', 1)}] {j['job_id']} ({j['channel_id']}): {j['stage']} / {j['status']}")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    ch_path = ROOT / "channels" / f"{args.channel}.json"
    if not ch_path.is_file():
        print(f"ERROR [CHANNEL_LOCK_MISSING]: {ch_path}", file=sys.stderr)
        return 2
    engine = _engine_scripts()
    date_tag = dt.datetime.now().strftime("%Y-%m-%d")
    job_id = _slugify(args.job_id) if args.job_id else f"{date_tag}-{args.channel}-{_slugify(args.topic)[:24]}"
    jobs_base = ROOT / "jobs"
    res = subprocess.run(
        [sys.executable, str(engine / "init_project.py"), job_id, "--channel", str(ch_path), "--base", str(jobs_base)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if res.returncode != 0:
        print(res.stderr or res.stdout, file=sys.stderr)
        return res.returncode

    q = _load_queue()
    entry = {
        "job_id": job_id,
        "channel_id": args.channel,
        "topic": args.topic,
        "stage": "draft",
        "status": "queued",
        "priority": args.priority,
        "updated_at": _now_iso(),
    }
    q["jobs"] = [j for j in q.get("jobs", []) if j.get("job_id") != job_id]
    q["jobs"].append(entry)
    _save_queue(q)
    _log_event("job_new", entry)
    if args.json:
        print(json.dumps({"created": True, "job": entry, "job_dir": str(jobs_base / job_id)}, ensure_ascii=False, indent=2))
    else:
        print(f"Yeni is acildi: {job_id} -> {jobs_base / job_id}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    engine = _engine_scripts()
    job_dir = ROOT / "jobs" / args.job_id
    state_path = job_dir / "state.json"
    if not state_path.is_file():
        print(f"ERROR [JOB_STATE_MISSING]: {state_path}", file=sys.stderr)
        return 2
    state = json.loads(state_path.read_text(encoding="utf-8-sig"))
    ch_id = state.get("channel_id")
    ch_path = ROOT / "channels" / f"{ch_id}.json" if ch_id else None

    receipts_dir = job_dir / "receipts"
    receipt_files = sorted(receipts_dir.glob("*.json")) if receipts_dir.is_dir() else []
    cur_stage = str(state.get("current_stage") or "draft")
    req_idx = STAGE_FLOW.index(cur_stage) if cur_stage in STAGE_FLOW else 0
    required_stages = [s for s in STAGE_FLOW[1:req_idx + 1] if (receipts_dir / f"{s}.json").is_file() or s == cur_stage]
    stages_to_check = sorted(set(required_stages) | {rf.stem for rf in receipt_files})

    results: dict[str, dict] = {}
    all_ok = bool(stages_to_check)
    for stage in stages_to_check:
        cmd = [sys.executable, str(engine / "stage_gate.py"), "verify", "--job-dir", str(job_dir), "--stage", stage, "--json"]
        if ch_path and ch_path.is_file():
            cmd.extend(["--channel", str(ch_path)])
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        try:
            data = json.loads(res.stdout)
        except json.JSONDecodeError:
            data = {"passed": False, "failures": [res.stderr.strip() or "verify error"]}
        results[stage] = data
        if res.returncode != 0:
            all_ok = False

    payload = {"job_id": args.job_id, "all_passed": all_ok, "stages": results}
    _log_event("job_check", {"job_id": args.job_id, "all_passed": all_ok, "count": len(results)})
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"[CHECK {'PASS' if all_ok else 'FAIL'}] {args.job_id} ({len(results)} receipts)")
        for st, info in results.items():
            print(f"  - {st}: {'PASS' if info.get('passed') else 'FAIL'}")
    return 0 if all_ok else 1


def _next_command(job_id: str, channel_id: str, current_stage: str, engine: Path) -> tuple[str, str]:
    idx = STAGE_FLOW.index(current_stage) if current_stage in STAGE_FLOW else 0
    nxt = STAGE_FLOW[min(idx + 1, len(STAGE_FLOW) - 1)]
    jdir = f"jobs/{job_id}"
    ch = f"channels/{channel_id}.json"
    cmds = {
        "data_ok": f"python scripts/fact_check_sis.py --input {jdir}/00-source/questions.json --handbook {jdir}/00-source/handbook.pdf --channel {ch} --run-gemini --out-report {jdir}/05-exports/data_ok.json --json",
        "audio_ok": f"python {engine / 'audio_verify.py'} --manifest {jdir}/04-audio/tts/manifest.json --channel {ch} --out-report {jdir}/05-exports/audio_ok.json --json",
        "sample_ok": f"node {engine / 'render_carousel.mjs'} {jdir}/03-graphics/slides.json --format video-16x9 --canary 2 --out {jdir}/03-graphics/canary --json",
        "rendered": f"node {engine / 'render_carousel.mjs'} {jdir}/03-graphics/slides.json --format video-16x9 --out {jdir}/03-graphics/frames --json && python {engine / 'assemble.py'} --frames {jdir}/03-graphics/frames --manifest {jdir}/04-audio/tts/manifest.json --out {jdir}/05-exports/final.mp4 --channel {ch} --json",
        "qc_passed": f"python scripts/qc_sis.py {jdir}/05-exports/final.mp4 --channel {ch} --out-report {jdir}/05-exports/qc_video.json --json",
        "uploaded_private": f"python {engine / 'yt_upload.py'} --video {jdir}/05-exports/final.mp4 --title \"<TITLE>\" --channel {ch} --dry-run --json",
    }
    if channel_id == "pass-test-us":
        # Remotion template for 3-option sign questions; see templates/pass-test/README.md
        build = f"python templates/pass-test/build_long.py --content {jdir}/00-source/content.json --out-dir {jdir}/05-exports"
        cmds["sample_ok"] = f"{build} --sample"
        cmds["rendered"] = f"{build} --render-evidence {jdir}/05-exports/render_evidence.json"
    return nxt, cmds.get(nxt, f"python scripts/factory.py check --job-id {job_id} --json")


def cmd_next(args: argparse.Namespace) -> int:
    q = _load_queue()
    pending = [j for j in q.get("jobs", []) if j.get("status") != "done"]
    pending.sort(key=lambda j: (int(j.get("priority", 99)), str(j.get("updated_at", ""))))
    lock_id = LOCK_PATH.read_text(encoding="utf-8").strip() if LOCK_PATH.is_file() else None
    if not pending:
        payload = {"has_job": False, "active_lock": lock_id}
        print(json.dumps(payload, indent=2) if args.json else "Kuyrukta bekleyen is yok.")
        return 0
    job = pending[0]
    engine = _engine_scripts()
    nxt, cmd = _next_command(job["job_id"], job["channel_id"], job.get("stage", "draft"), engine)
    payload = {"has_job": True, "active_lock": lock_id, "job": job, "next_stage": nxt, "command": cmd}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Siradaki: {job['job_id']} ({job['channel_id']}) -> {nxt}\nKomut: {cmd}")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    removed: list[str] = []
    if LOCK_PATH.is_file():
        LOCK_PATH.unlink()
        removed.append(str(LOCK_PATH.relative_to(ROOT)))
    jobs_dir = ROOT / "jobs"
    if jobs_dir.is_dir():
        for pattern in ("*.tmp", "*.bak"):
            for tf in jobs_dir.rglob(pattern):
                tf.unlink()
                removed.append(str(tf.relative_to(ROOT)))
    _log_event("clean", {"removed": removed})
    if args.json:
        print(json.dumps({"cleaned": True, "removed": removed}, ensure_ascii=False, indent=2))
    else:
        print(f"Temizlendi ({len(removed)} oge).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="sis Factory Operator CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("status", "next", "clean"):
        p = sub.add_parser(name)
        p.add_argument("--json", action="store_true")
    p_new = sub.add_parser("new")
    p_new.add_argument("--channel", required=True)
    p_new.add_argument("--topic", required=True)
    p_new.add_argument("--job-id", default=None)
    p_new.add_argument("--priority", type=int, default=1)
    p_new.add_argument("--json", action="store_true")
    p_chk = sub.add_parser("check")
    p_chk.add_argument("--job-id", required=True)
    p_chk.add_argument("--json", action="store_true")

    args = parser.parse_args()
    handlers = {"status": cmd_status, "new": cmd_new, "check": cmd_check, "next": cmd_next, "clean": cmd_clean}
    return handlers[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
