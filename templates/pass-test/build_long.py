#!/usr/bin/env python3
"""build_long.py - one 16:9 (1920x1080, 30 fps) Pass Test video from a question file.

    python build_long.py --content content/long1_v1.json --sample       # voice, timing, checks, sample frames
    python build_long.py --content ... --render-evidence render_evidence.json    # render what was reviewed + QC
    python build_long.py --content ... --limit 1 --sample               # quick test with the first question
    python build_long.py --content ... --qc-only                        # check the finished MP4 again

Each question: question and options, wrong options eliminated one by one, correct answer last. Hardest first.
Output folder (default out/<content name>/, change with --out-dir): props.json, chapters.txt, word_sync.json,
render_evidence.json (review receipt, gates closed), ornek_kareler/, final.mp4, final_qc.json.
Nothing is published or uploaded.
"""
import argparse
import hashlib
import os
import re
import sys
from pathlib import Path

import numpy as np

import make_music
import pt_common as C
from production_gate import require_render_evidence, write_receipt_draft
from voice_config import require_approved_long_rates

COMPOSITION = "PassTestLong"
BED_DBFS = -38.0             # the soft bed, measured as RMS; the narration sits well above it
HOOK_MAX_SECONDS = 5.0       # owner rule: hook of 5 s at most, then question 1
HOOK_LEAD, HOOK_TAIL = 0.15, 0.3
OUTRO_SECONDS = 10.0
GAP_SECONDS = 0.6            # between questions
HOLD_SECONDS = 1.5           # on screen after the answer's last word
MIN_SECONDS = 8 * 60         # a full video only; not for --limit


class Job:
    """Paths of one video."""

    def __init__(self, content: Path, out_dir: Path, limit: int):
        self.content, self.limit = content.resolve(), limit
        name = content.stem + (f"_ilk{limit}" if limit else "")
        self.out = (out_dir or C.OUT_ROOT / name).resolve()
        # public/voice is shared by all videos, so the track's name carries its output folder
        tag = f"{name}_{hashlib.sha1(str(self.out).encode('utf-8')).hexdigest()[:8]}"
        self.audio_rel = f"voice/{tag}.wav"
        self.audio = C.HERE / "public" / self.audio_rel
        self.work = C.WORK / tag
        self.props, self.video = self.out / "props.json", self.out / "final.mp4"
        self.sync, self.receipt = self.out / "word_sync.json", self.out / "render_evidence.json"
        for folder in (self.out, self.work, C.VOICE_DIR):
            folder.mkdir(parents=True, exist_ok=True)


# ----------------------------------------------------------------------------- content checks

def drawn_signs() -> set:
    src = (C.HERE / "src" / "questionModel.ts").read_text(encoding="utf-8")
    block = src[src.index("export type SignId"):]
    return set(re.findall(r"'([a-z0-9_]+)'", block[:block.index(";")]))


def official_signs() -> set:
    return set(C.load_json(C.HERE / "src" / "fhwaSignAssets.json"))


def content_problems(content: dict) -> list:
    """Checks of the question file itself, before any voice is made."""
    out, seen, signs = [], set(), drawn_signs()
    earlier = [] if not C.SHORTS_CONTENT.is_file() else C.load_json(C.SHORTS_CONTENT)["questions"]
    earlier_options = {tuple(sorted(o["text"].lower() for o in e["options"])) for e in earlier}
    if content["intro_hook"] in {e["hook"] for e in earlier}:
        out.append("the intro hook repeats a Short's hook")
    for e in content["questions"]:
        q = e["id"]
        if [o["letter"] for o in e["options"]] != ["A", "B", "C"] or e["correct"] not in "ABC":
            out.append(f"{q}: needs options A, B, C and one correct letter")
            continue
        for o in e["options"]:
            if o["sign"] not in signs:
                out.append(f"{q}: sign '{o['sign']}' is not drawn (SignId in src/questionModel.ts)")
            if len(o["text"]) > 40:
                out.append(f"{q}: option text too long for the row ({len(o['text'])} characters)")
        key = tuple(sorted(o["text"].lower() for o in e["options"]))
        if key in seen:
            out.append(f"{q}: same options as another question of this video")
        if key in earlier_options:
            out.append(f"{q}: repeats an earlier Short")
        seen.add(key)
        if C.correct_option(e)["text"].lower() in e["explainText"].lower():
            out.append(f"{q}: the explanation of the wrong options gives the correct answer away")
        eliminated = re.findall(r"\bNot ([ABC])\b", e["explainText"])
        if sorted(eliminated) != sorted(set("ABC") - {e["correct"]}):
            out.append(f"{q}: the explanation must say 'Not X' once for each wrong option, found {eliminated}")
    texts = [content["title"], content["intro_hook"], content["outro_title"], content["outro_subtitle"]]
    for e in content["questions"]:
        texts += [e["explainText"], e["answerExplain"], *(o["text"] for o in e["options"])]
    out += [f"banned phrase: {x}" for x in C.banned_phrases(texts)]
    return out


# ----------------------------------------------------------------------------- build

def build_intro(content: dict, model, rate: str, job: Job) -> dict:
    """The spoken hook, at most HOOK_MAX_SECONDS including its pauses."""
    line = {"key": "hook", "text": content["intro_hook"], "tokens": C.normalize_words(content["intro_hook"])}
    v = C.voice_lines([line], {"question": rate}, model, job.work / "hook", lead=HOOK_LEAD)
    seconds = v["end"]["hook"] + HOOK_TAIL
    if seconds > HOOK_MAX_SECONDS:
        raise SystemExit(f"Kanca {seconds:.1f} sn suruyor, kural en fazla {HOOK_MAX_SECONDS:.0f} sn: intro_hook kisaltilmali")
    words, _ = C.display_onsets(line["tokens"], 0, line["text"], v["onset"])
    return {"mix": v["mix"], "seconds": seconds, "words": words, "record": C.line_record([line], v)["hook"]}


def build(job: Job) -> dict:
    try:
        rates = require_approved_long_rates(C.DEFAULT_VOICE)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    content = C.load_content(job.content, job.limit)
    problems = content_problems(content)
    if problems:
        raise SystemExit("Soru dosyasi kaldi:\n  " + "\n  ".join(problems))
    missing = sorted({o["sign"] for e in content["questions"] for o in e["options"]} - official_signs())
    if missing:
        print(f"UYARI: resmi FHWA gorseli olmayan tabelalar cizimle gosterilir: {missing}")
    model = C.load_whisper()
    ordered = sorted(content["questions"], key=lambda e: -int(e["difficulty"]))     # stable: ties keep the file order
    total = len(ordered)
    intro = build_intro(content, model, rates["intro"], job)

    blocks, voices, speech, cursor = [], [], [], 0.0      # cursor: seconds from the end of the intro
    for number, e in enumerate(ordered, start=1):
        print(f"[{number}/{total}] {e['id']}")
        lines = C.question_lines(number, e)
        v = C.voice_lines(lines, rates, model, job.work / f"q{number:02d}")
        timeline, flags = C.base_timeline(lines, e, v["onset"], v["offset"], v["matched"], v["mix"])
        timeline["lineRecord"] = C.line_record(lines, v)
        if not all(flags.values()):
            print(f"  UYARI: zamani tahminle bulunan olay var: {[k for k, ok in flags.items() if not ok]}")
        duration = round(timeline["endAt"] + HOLD_SECONDS, 3)
        blocks.append({
            "questionNo": number, "batchId": e["id"], "start": round(cursor, 3), "duration": duration,
            "difficulty": int(e["difficulty"]),
            "data": {"questionNo": number, "total": total, "hook": C.HEADLINE, "sign": C.correct_option(e)["sign"],
                     "options": e["options"], "correct": e["correct"], "timeline": timeline,
                     "source": {"basis": e.get("basis", ""), "sources": e.get("sources", [])}},
        })
        voices.append(v["mix"])
        speech += C.speech_lengths(lines, v)
        cursor += duration + GAP_SECONDS

    seconds = intro["seconds"] + cursor + OUTRO_SECONDS
    track = np.zeros(int(round(seconds * C.SR)), dtype=np.float32)
    hook = intro["mix"][:int(round(intro["seconds"] * C.SR))]
    track[:len(hook)] += hook
    for b, mix in zip(blocks, voices):
        s = int(round((intro["seconds"] + b["start"]) * C.SR))
        piece = mix[:int(round(b["duration"] * C.SR))]
        track[s:s + len(piece)] += piece
    bed = make_music.build(seconds)[:len(track)]
    track[:len(bed)] += (bed * (10 ** (BED_DBFS / 20.0) / float(np.sqrt(np.mean(bed ** 2))))).astype(np.float32)
    mixed = str(job.work / "mixed.wav")
    C.write_wav(mixed, track, C.SR)
    C.loudnorm_two_pass(mixed, str(job.audio))

    props = {
        "title": content["title"], "introSeconds": round(intro["seconds"], 3), "outroSeconds": OUTRO_SECONDS,
        "totalSeconds": round(seconds, 3), "audioSrc": job.audio_rel,
        "intro": {"hook": content["intro_hook"], "words": intro["words"], "record": intro["record"]},
        "outroTitle": content["outro_title"], "outroSubtitle": content["outro_subtitle"],
        "watermark": content.get("watermark", "PASS TEST"), "blocks": blocks,
    }
    C.write_json(job.props, props)
    marks = [(0.0, "Intro")] + [(props["introSeconds"] + b["start"], f"Question {b['questionNo']} of {total}") for b in blocks]
    marks.append((props["introSeconds"] + cursor, "Result"))
    (job.out / "chapters.txt").write_text(
        "".join(f"{int(t) // 60}:{int(t) % 60:02d} {label}\n" for t, label in marks), encoding="utf-8", newline="\n")
    print(f"sure {seconds / 60:.1f} dakika")

    report, _, _ = C.measure_sync(str(job.audio), spans(props), model, job.work)
    C.write_json(job.sync, report)
    print(f"ses-yazi farki en fazla {report['worst_s']} sn, duyulmayan sozcuk {len(report['unmatched_tokens'])}/{report['tokens_expected']}")
    write_receipt_draft(job.receipt, job.props, job.audio, job.content, COMPOSITION, job.sync,
                        C.voice_record(speech, rates["question"]))

    fails = []
    if not job.limit and seconds < MIN_SECONDS:
        fails.append(f"video {seconds:.0f} sn, en az {MIN_SECONDS} sn olmali")
    for b in blocks:
        fails += [f"Q{b['questionNo']}: {x}" for x in C.timeline_problems(b["data"]["timeline"], b["data"]["correct"])]
    if not C.verify_template(job.props):
        fails.append("checks/verify_template.mjs kaldi")
    if fails:
        raise SystemExit("KONTROL KALDI, render yok:\n  " + "\n  ".join(fails))
    print(f"Kontroller gecti. Inceleme fisi: {job.receipt}")
    return props


# ----------------------------------------------------------------------------- render + QC

def spans(props: dict) -> list:
    out = [{"question": "INTRO", "line": "hook", "record": props["intro"]["record"], "base": 0.0}]
    for b in props["blocks"]:
        base = props["introSeconds"] + b["start"]
        out += [{"question": b["batchId"], "line": key, "record": rec, "base": base}
                for key, rec in b["data"]["timeline"]["lineRecord"].items()]
    return out


def sample(job: Job, props: dict) -> None:
    """Sample frames of the two longest questions (stage sample_ok)."""
    def size(b: dict) -> int:
        return max(len(o["text"]) for o in b["data"]["options"]) + len(b["data"]["timeline"]["explainText"])
    for b in sorted(props["blocks"], key=size, reverse=True)[:2]:
        base = props["introSeconds"] + b["start"]
        C.stills(COMPOSITION, job.props, job.out / "ornek_kareler",
                 [(f"q{b['questionNo']:02d}_{name}", base + t) for name, t in C.sample_moments(b["data"]["timeline"])])


def render(job: Job, evidence: str) -> None:
    if job.video.exists():
        raise SystemExit(f"Render blocked: output already exists: {job.video}")
    expected = C.load_json(job.sync)["tokens_expected"]
    require_render_evidence(evidence, job.props, job.audio, job.content, COMPOSITION, expected)
    C.remotion("render", COMPOSITION, job.video, f"--props={job.props}")


def qc(job: Job) -> int:
    if not job.video.is_file():
        raise SystemExit(f"video yok: {job.video}")
    props = C.load_json(job.props)
    checks = C.container_checks(str(job.video), 1920, 1080, props["totalSeconds"])
    report, _, _ = C.measure_sync(str(job.video), spans(props), C.load_whisper(), job.work / "qc")
    checks.update(C.sync_checks(report))
    return C.finish_qc(job.video, checks, report, job.out / "final_qc.json")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content", type=Path, default=os.environ.get("PT_CONTENT") or C.HERE / "content" / "long1_v1.json")
    ap.add_argument("--out-dir", type=Path, help="default: out/<content name>/")
    ap.add_argument("--limit", type=int, default=0, help="only the first N questions (test)")
    ap.add_argument("--sample", action="store_true", help="also render sample frames of the two longest questions")
    ap.add_argument("--render-evidence", help="reviewed render_evidence.json: renders the existing build")
    ap.add_argument("--qc-only", action="store_true")
    a = ap.parse_args(argv)
    job = Job(Path(a.content), a.out_dir, a.limit)
    if a.render_evidence:
        render(job, a.render_evidence)
    if a.render_evidence or a.qc_only:
        return qc(job)
    props = build(job)
    if a.sample:
        sample(job, props)
    return 0


if __name__ == "__main__":
    sys.exit(main())
