#!/usr/bin/env python3
"""make_short.py - one Pass Test question as a 9:16 (1080x1920, 30 fps) Short.

    python make_short.py --id S_Q03 --sample                                     # voice, timing, checks, frames
    python make_short.py --id LP19 --content content/long1_v1.json --hook "..."  # a question of the long video
    python make_short.py --id S_Q03 --render-evidence out/short_S_Q03/render_evidence.json
    python make_short.py --id S_Q03 --qc-only

Order: hook, question and options, wrong options eliminated one by one, correct answer last, pointer to the long video.
Output folder (default out/short_<id>/, change with --out-dir): props.json, word_sync.json, render_evidence.json
(review receipt, gates closed), ornek_kareler/, short.mp4, short_qc.json. Nothing is published or uploaded.
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np

import pt_common as C
from production_gate import require_render_evidence, write_receipt_draft
from voice_config import DEFAULT_RATE, require_approved_voice

COMPOSITION = "PassTestQuestion"

# Layout constants copied from LAYOUT in src/questionModel.ts, for the on-screen checks of the MP4.
# checks/verify_template.mjs fails when they drift.
OPTION_TOP = 926
OPTION_H = 144
OPTION_GAP = 14
BAR_Y = 314
BAR_X = 60
BAR_W = 860
LABEL_BOX = (346, 398, 60, 920)           # y0, y1, x0, x1: "QUESTION NN" label (yellow text), hook box top
ROW_STRIKE_X = (300, 900)                  # x range of a strike on an answer row (text starts at x 296)
ROW_STRIKE_Y = (60, 84)                    # strike bar rows inside a row: centre of the row +/- 12 px
ROW_GREEN_STRIP = (300, 800)               # x range of the green-reveal strip at the top of a row
COLOR_ROW_G = 40                           # #10284D
COLOR_GREEN_G = 158                        # #1E9E5A
OPTION_X = 60                              # answer row left edge (LAYOUT.optionX)
BADGE_INSET = 18                           # letter badge inset inside a row (LAYOUT.row.badgeX)
BADGE_SIZE = 92                            # letter badge diameter (LAYOUT.row.badgeSize)


def find_question(content: dict, question_id: str) -> tuple:
    """(question, its number, total). A long-video question keeps the number it has in that video (hardest first)."""
    qs = content["questions"]
    if not all("number" in q for q in qs):
        qs = [{**q, "number": k} for k, q in enumerate(sorted(qs, key=lambda q: -int(q["difficulty"])), start=1)]
    e = next((q for q in qs if q["id"] == question_id), None)
    if e is None:
        raise SystemExit(f"{question_id} bu dosyada yok. Olanlar: {', '.join(q['id'] for q in qs)}")
    return e, e["number"], content.get("total", len(qs))


# ----------------------------------------------------------------------------- build

def build(a, out: Path, audio_rel: str, work: Path) -> dict:
    try:
        require_approved_voice(C.DEFAULT_VOICE, DEFAULT_RATE)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    e, number, total = find_question(C.load_content(a.content), a.id)
    hook = (a.hook or e.get("hook") or "").strip()
    if not hook:
        raise SystemExit("Bu sorunun kancasi yok: --hook \"...\" ile verin (her videoda farkli)")
    missing = sorted({o["sign"] for o in e["options"]} - set(C.load_json(C.HERE / "src" / "fhwaSignAssets.json")))
    if missing:
        print(f"UYARI: resmi FHWA gorseli olmayan tabelalar cizimle gosterilir: {missing}")
    closing = f"Want all {C.num_to_words(total)} signs? Watch the full test in the long video."
    lines = C.question_lines(number, e, hook, closing)
    model = C.load_whisper()
    rates = {"question": DEFAULT_RATE, "explanation": DEFAULT_RATE}
    v = C.voice_lines(lines, rates, model, work)
    timeline, flags = C.base_timeline(lines, e, v["onset"], v["offset"], v["matched"], v["mix"])
    if not all(flags.values()):
        print(f"  UYARI: zamani tahminle bulunan olay var: {[k for k, ok in flags.items() if not ok]}")
    closing_words = C.word_onsets(lines, "closing", closing, v["onset"])
    timeline.update(hookWords=C.word_onsets(lines, "hook", hook, v["onset"]), closingAt=closing_words[0]["at"],
                    closingText=closing, closingWords=closing_words, lineRecord=C.line_record(lines, v))
    mixed = str(work / "mixed.wav")
    C.write_wav(mixed, v["mix"], C.SR)
    audio = C.HERE / "public" / audio_rel
    C.loudnorm_two_pass(mixed, str(audio))

    props = {"id": e["id"], "questionNo": number, "total": total, "hook": C.HEADLINE, "hookText": hook,
             "sign": C.correct_option(e)["sign"], "options": e["options"], "correct": e["correct"],
             "audioSrc": audio_rel, "timeline": timeline, "source": {"basis": e.get("basis", "")}}
    props_path = out / "props.json"
    C.write_json(props_path, props)
    report, _, _ = C.measure_sync(str(audio), spans(props), model, work)
    C.write_json(out / "word_sync.json", report)
    print(f"sure {timeline['endAt'] + C.TAIL_SECONDS:.1f} sn; ses-yazi farki en fazla {report['worst_s']} sn, "
          f"duyulmayan sozcuk {len(report['unmatched_tokens'])}/{report['tokens_expected']}")
    write_receipt_draft(out / "render_evidence.json", props_path, audio, a.content, COMPOSITION,
                        out / "word_sync.json", C.voice_record(C.speech_lengths(lines, v), DEFAULT_RATE))
    fails = C.timeline_problems(timeline, e["correct"])
    if not C.verify_template(props_path):
        fails.append("checks/verify_template.mjs kaldi")
    if fails:
        raise SystemExit("KONTROL KALDI, render yok:\n  " + "\n  ".join(fails))
    print(f"Kontroller gecti. Inceleme fisi: {out / 'render_evidence.json'}")
    return props


def spans(props: dict) -> list:
    return [{"question": props["id"], "line": key, "record": rec, "base": 0.0}
            for key, rec in props["timeline"]["lineRecord"].items()]


# ----------------------------------------------------------------------------- on-screen checks of the MP4

def count_yellow(sl: np.ndarray) -> int:
    """Pixels close to the template yellow (#FFC72C)."""
    return int(((sl[..., 0] > 200) & (sl[..., 1] > 160) & (sl[..., 1] < 230) & (sl[..., 2] < 120)).sum())


def qc_screen(mp4: str) -> dict:
    """Decode frames and measure on-screen events: label, bar, and per row strike, green reveal and letter badge."""
    import av
    c = av.open(mp4)
    v = c.streams.video[0]
    v.thread_type = "AUTO"
    times, label, bar, red, green = [], [], [], [[], [], []], [[], [], []]
    badge = [[], [], []]
    for frame in c.decode(v):
        t = float(frame.time)
        img = frame.to_ndarray(format="rgb24").astype(np.int16)
        y0, y1, x0, x1 = LABEL_BOX
        label.append(count_yellow(img[y0:y1, x0:x1]))
        bar.append(count_yellow(img[BAR_Y:BAR_Y + 16, BAR_X:BAR_X + BAR_W]))
        times.append(t)
        for i in range(3):
            top = OPTION_TOP + i * (OPTION_H + OPTION_GAP)
            sx0, sx1 = ROW_STRIKE_X
            zone = img[top + ROW_STRIKE_Y[0]:top + ROW_STRIKE_Y[1], sx0:sx1]
            red[i].append(int(((zone[..., 0] > 200) & (zone[..., 1] < 130) & (zone[..., 2] < 130)).sum()))
            gx0, gx1 = ROW_GREEN_STRIP
            gz = img[top + 8:top + 16, gx0:gx1, 1]
            green[i].append((float(gz.mean()) - COLOR_ROW_G) / (COLOR_GREEN_G - COLOR_ROW_G))
            # Letter badge: a solid yellow disc drawn when the row itself appears (its text is revealed word by word).
            bx0, by0 = OPTION_X + BADGE_INSET, top + BADGE_INSET
            badge[i].append(count_yellow(img[by0:by0 + BADGE_SIZE, bx0:bx0 + BADGE_SIZE]))
    c.close()
    return {"t": times, "label": label, "bar": bar, "red": red, "green": green, "badge": badge}


def first_time(ts, values, pred):
    for t, v in zip(ts, values):
        if pred(v):
            return t
    return None


def screen_checks(mp4: str, props: dict, heard: dict) -> dict:
    """On-screen events of the decoded frames against the words heard in the MP4 itself."""
    scr = qc_screen(mp4)
    ts = scr["t"]
    row = {o["letter"]: i for i, o in enumerate(props["options"])}
    correct = row[props["correct"]]
    out = {}

    def sync(name, screen_t, spoken_t):
        ok = screen_t is not None and abs(screen_t - spoken_t) <= C.SYNC_TOLERANCE
        out[f"screen: {name}"] = (ok, f"screen {screen_t}, spoken {spoken_t}")

    sync("question label", first_time(ts, scr["label"], lambda v: v > 300), heard["counterAt"])
    sync("progress bar", first_time(ts, scr["bar"], lambda v: v > 20), heard["counterAt"])
    for i, o in enumerate(props["options"]):
        sync(f"row {o['letter']}", first_time(ts, scr["badge"][i], lambda v: v > 1500), heard["optionAt"][i])
    for s in heard["strikes"]:
        sync(f"strike {s['letter']}", first_time(ts, scr["red"][row[s["letter"]]], lambda v: v > 40), s["at"])
    green = [first_time(ts, g, lambda v: v >= 0.2) for g in scr["green"]]
    sync("correct answer", green[correct], heard["answerAt"])
    wrong = [i for i in range(3) if i != correct and green[i] is not None]
    out["screen: no wrong answer turns green"] = (not wrong, wrong)
    return out


def qc(a, out: Path, work: Path) -> int:
    mp4, props = out / "short.mp4", C.load_json(out / "props.json")
    if not mp4.is_file():
        raise SystemExit(f"video yok: {mp4}")
    checks = C.container_checks(str(mp4), 1080, 1920, props["timeline"]["endAt"] + C.TAIL_SECONDS)
    report, a48, heard = C.measure_sync(str(mp4), spans(props), C.load_whisper(), work / "qc")
    checks.update(C.sync_checks(report))
    e = {"options": props["options"], "correct": props["correct"], "explainText": props["timeline"]["explainText"],
         "answerExplain": props["timeline"]["answerExplain"]}
    lines = C.question_lines(props["questionNo"], e, props["hookText"], props["timeline"]["closingText"])
    heard_timeline, _ = C.base_timeline(lines, e, *heard[props["id"]], a48)
    checks.update(screen_checks(str(mp4), props, heard_timeline))
    return C.finish_qc(mp4, checks, report, out / "short_qc.json")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", required=True, help="question id in the content file")
    ap.add_argument("--content", type=Path, default=C.SHORTS_CONTENT)
    ap.add_argument("--hook", help="spoken and written hook; default: the question's own hook")
    ap.add_argument("--out-dir", type=Path, help="default: out/short_<id>/")
    ap.add_argument("--sample", action="store_true", help="also render sample frames")
    ap.add_argument("--render-evidence", help="reviewed render_evidence.json: renders the existing build")
    ap.add_argument("--qc-only", action="store_true")
    a = ap.parse_args(argv)
    a.content = a.content.resolve()
    out = (a.out_dir or C.OUT_ROOT / f"short_{a.id}").resolve()
    tag = f"short_{a.id}_{hashlib.sha1(str(out).encode('utf-8')).hexdigest()[:8]}"
    audio_rel, work = f"voice/{tag}.wav", C.WORK / tag
    for folder in (out, work, C.VOICE_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    if a.render_evidence:
        if (out / "short.mp4").exists():
            raise SystemExit(f"Render blocked: output already exists: {out / 'short.mp4'}")
        require_render_evidence(a.render_evidence, out / "props.json", C.HERE / "public" / audio_rel, a.content,
                                COMPOSITION, C.load_json(out / "word_sync.json")["tokens_expected"])
        C.remotion("render", COMPOSITION, out / "short.mp4", f"--props={out / 'props.json'}")
    if a.render_evidence or a.qc_only:
        return qc(a, out, work)
    props = build(a, out, audio_rel, work)
    if a.sample:
        C.stills(COMPOSITION, out / "props.json", out / "ornek_kareler", C.sample_moments(props["timeline"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
