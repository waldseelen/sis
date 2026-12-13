#!/usr/bin/env python3
"""pt_common.py - shared parts of make_short.py and build_long.py: voice, audio, whisper timing, script rules.

Voice backend: PT_TTS=azure uses ../../scripts/tts_azure.py (official free tier, needs AZURE_SPEECH_KEY and
AZURE_SPEECH_REGION); PT_TTS=edge uses the free edge-tts endpoint, which refuses long builds from time to time.
Without PT_TTS, Azure is used when its key is set. Clips are cached in work/tts, so a stopped build continues
where it ended.
"""

import asyncio
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

from voice_config import DEFAULT_RATE, DEFAULT_VOICE, SETTINGS

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT_ROOT = HERE / "out"                     # ignored by git
WORK = HERE / "work"                        # ignored by git
VOICE_DIR = HERE / "public" / "voice"       # ignored by git; Remotion plays audio only from public/
SHORTS_CONTENT = HERE / "content" / "shorts_v1.json"
CHANNEL = REPO / "channels" / "pass-test-us.json"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
WHISPER_MODEL = "small.en"

FPS = 30
SR = 48000
TAIL_SECONDS = 1.0           # matches TAIL_SECONDS in src/questionModel.ts
BREATH_SECONDS = 0.7         # between the last option and "Not A": a breath, not a countdown
MAX_WAIT_SECONDS = 2.0       # longest allowed silence between the options and the first elimination
SYNC_TOLERANCE = 0.30        # seconds, owner requirement (word sync and on-screen events)
TARGET_LUFS = -15.5          # owner range -16..-14, aimed mid-range (AAC re-encode moves it a little)
TRUE_PEAK_DB = -1.5
HEADLINE = "What does this sign mean?"
BANNED = re.compile(r"\bpick (a|one|your)\b|\ba, b,? or c\b|\bcount ?down\b|\bseconds? (left|to answer)\b", re.I)


# ----------------------------------------------------------------------------- text helpers

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
        "fifteen sixteen seventeen eighteen nineteen").split()
TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}


def num_to_words(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        t, r = divmod(n, 10)
        return TENS[t * 10] + ("" if r == 0 else " " + ONES[r])
    raise ValueError(f"number out of range for narration: {n}")


def normalize_words(text: str) -> list:
    """Lower-case word tokens with digits spelled out, for comparing script and transcript."""
    t = text.lower().replace("\u2019", "'")
    t = re.sub(r"\d+", lambda m: num_to_words(int(m.group())), t)
    t = re.sub(r"[^a-z' ]+", " ", t)
    out = []
    for w in t.split():
        w = w.replace("'", "")
        if w:
            out.append(w)
    return out


def token_match(ref: list, hyp: list) -> float:
    """Share of reference tokens found in order in the hypothesis (difflib alignment)."""
    if not ref:
        return 0.0
    sm = difflib.SequenceMatcher(None, canon(ref), canon(hyp), autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(ref)


# ----------------------------------------------------------------------------- audio helpers


def ffmpeg(*args) -> None:
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def ffmpeg_capture(*args) -> str:
    proc = subprocess.run([FFMPEG, "-hide_banner", "-nostats", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    return proc.stderr


def tts_backend() -> str:
    return os.environ.get("PT_TTS") or ("azure" if os.environ.get("AZURE_SPEECH_KEY") else "edge")


def _edge(text: str, rate: str, out: str, attempts: int = 3) -> None:
    """edge-tts sometimes drops the connection before any audio arrives: a few tries, then stop with advice."""
    import edge_tts
    last = None
    for k in range(attempts):
        if k:
            time.sleep(10 * k)
        try:
            asyncio.run(edge_tts.Communicate(text, DEFAULT_VOICE, rate=rate).save(out))
            if os.path.getsize(out) > 0:
                return
            last = RuntimeError("empty audio")
        except Exception as exc:  # noqa: BLE001 - any service error is retried, then reported
            last = exc
    raise SystemExit(f"Ucretsiz ses servisi {attempts} denemede de yanit vermedi ({type(last).__name__}). Hazir parcalar "
                     "saklandi; ayni komut kaldigi yerden devam eder. Kalici cozum: Azure anahtari (README).")


def _azure(text: str, rate: str, folder: str) -> str:
    """One clip through the repo's own scripts/tts_azure.py. It speaks with the voice and speed of the channel file."""
    tts = load_json(CHANNEL)["tts"]
    if tts["voice"] != DEFAULT_VOICE or round((float(tts["speed"]) - 1) * 100) != int(rate.rstrip("%")):
        raise SystemExit(f"Kanal sesi ({tts['voice']}, {tts['speed']}) ile onayli ses ({DEFAULT_VOICE}, {rate}) farkli")
    segments = os.path.join(folder, "segments.json")
    with open(segments, "w", encoding="utf-8") as fh:
        json.dump([{"id": "clip", "text": text}], fh, ensure_ascii=False)
    subprocess.run([sys.executable, str(REPO / "scripts" / "tts_azure.py"), segments, "--channel", str(CHANNEL),
                    "--outdir", folder], check=True, stdout=subprocess.DEVNULL)
    return os.path.join(folder, "clip.wav")


def synth(text: str, rate: str = DEFAULT_RATE) -> np.ndarray:
    """One spoken clip at 48 kHz mono. Cached by backend, voice, rate and text, shared by long videos and Shorts."""
    backend = tts_backend()
    key = hashlib.sha1(f"{backend}|{DEFAULT_VOICE}|{rate}|{text}".encode("utf-8")).hexdigest()[:16]
    wav = WORK / "tts" / f"{key}.wav"
    if not wav.is_file():
        wav.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=wav.parent) as tmp:
            if backend == "azure":
                raw = _azure(text, rate, tmp)
            elif backend == "edge":
                raw = os.path.join(tmp, "clip.mp3")
                _edge(text, rate, raw)
            else:
                raise SystemExit(f"PT_TTS bilinmiyor: {backend} (edge ya da azure)")
            done = os.path.join(tmp, "done.wav")
            ffmpeg("-i", raw, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", done)
            os.replace(done, wav)
    return read_wav(str(wav))[0]


def to_16k(src: str, dst: str) -> np.ndarray:
    """Whisper input: the same audio as 16 kHz mono samples."""
    ffmpeg("-i", src, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", dst)
    return read_wav(dst)[0]


def read_wav(path: str):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        raw = w.readframes(w.getnframes())
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def write_wav(path: str, a: np.ndarray, sr: int) -> None:
    pcm = (np.clip(a, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def measure_loudnorm(path: str) -> dict:
    """Integrated loudness, true peak and LRA via ffmpeg loudnorm (print_format=json)."""
    err = ffmpeg_capture("-i", path, "-af", f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK_DB}:LRA=11:print_format=json",
                         "-f", "null", "-")
    blocks = re.findall(r"\{[^{}]*\}", err, flags=re.S)
    if not blocks:
        raise RuntimeError("loudnorm measurement produced no JSON:\n" + err[-800:])
    d = json.loads(blocks[-1])
    return {k: float(d[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh")} | {
        "target_offset": float(d["target_offset"])}


def loudnorm_two_pass(src: str, dst: str) -> dict:
    m = measure_loudnorm(src)
    af = (f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK_DB}:LRA=11:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=summary")
    ffmpeg("-i", src, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", dst)
    return m


# ----------------------------------------------------------------------------- whisper

_WHISPER = None


def load_whisper():
    global _WHISPER
    if _WHISPER is None:
        from faster_whisper import WhisperModel
        _WHISPER = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    return _WHISPER


def transcribe_words(model, a16: np.ndarray) -> list:
    """a16: float32 samples at 16 kHz (faster-whisper 1.2 with PyAV 19 fails on a path). [{word, start, end}]."""
    segments, _info = model.transcribe(a16, language="en", word_timestamps=True, beam_size=5, vad_filter=False)
    return [{"word": w.word.strip(), "start": float(w.start), "end": float(w.end)}
            for seg in segments for w in seg.words or []]


# Whisper writes lone spoken letters and a few words as homophones ('B' as 'be', 'C' as 'see'). Applied to BOTH the
# script and the transcript before they are compared, so a real reading error still shows.
CANON = {"be": "b", "bee": "b", "see": "c", "sea": "c", "up": "a", "wait": "weight"}


def canon(tokens: list) -> list:
    """Homophones as above; a final s is dropped too ('road signs' is often heard as 'roads signs')."""
    return [t[:-1] if len(t) > 3 and t.endswith("s") else t for t in (CANON.get(t, t) for t in tokens)]


def hyp_tokens(words: list) -> list:
    """Flatten whisper words into (token, start, end) triples; 'crossroad' is split as the narration says it."""
    out = []
    for w in words:
        s, e = w["start"], w["end"]
        for tok in normalize_words(w["word"]):
            if tok == "crossroad":
                out += [("cross", s, (s + e) / 2), ("road", (s + e) / 2, e)]
            else:
                out.append((tok, s, e))
    return out


ONSET_LEAD_MARGIN = 0.05     # whisper window starts this long before the measured audible onset (s)


def clip_lead_in(a: np.ndarray) -> float:
    """Seconds from the start of a TTS clip to its first audible sample (|x| > 0.01)."""
    idx = np.flatnonzero(np.abs(a) > 0.01)
    return float(idx[0]) / SR if idx.size else 0.0


def per_line_timing(model, lines: list, line_audio: dict):
    """Word onsets of every spoken line, each transcribed on its own.

    line_audio[key] = (t0, samples at 16 kHz): the audio of that line and where it starts on the timeline (s).
    Why per line: whole-file whisper drifts after pauses (measured: 'Question' heard at 2.92 s, real 3.70 s).
    Returns (onset, offset, matched per global token, coverage, heard tokens on the timeline)."""
    onset, offset, matched, heard = [], [], [], []
    for ln in lines:
        t0, a16 = line_audio[ln["key"]]
        hyp = hyp_tokens(transcribe_words(model, a16))
        on, off, m, _cov = align(ln["tokens"], hyp)
        onset += [t0 + x for x in on]
        offset += [t0 + x for x in off]
        matched += m
        heard += [(tok, t0 + s, t0 + e) for tok, s, e in hyp]
    return onset, offset, matched, sum(matched) / len(matched), heard


def voice_lines(lines: list, rates: dict, model, folder: Path, lead: float = 0.25) -> dict:
    """Voice, placement and measured word timing of one question (or Short). rates: {"question", "explanation"}."""
    folder.mkdir(parents=True, exist_ok=True)
    clips = {ln["key"]: synth(ln["text"], rates["explanation" if "explain" in ln["key"] else "question"]) for ln in lines}
    start = plan_times(lines, {k: len(a) / SR for k, a in clips.items()}, lead)
    line_audio, audible = {}, {}
    for key, a in clips.items():
        # Cut just before the clip's first sound, so whisper never has to place a word after leading silence.
        silence = clip_lead_in(a)
        audible[key] = start[key] + silence
        cut = max(0.0, silence - ONSET_LEAD_MARGIN)
        wav = str(folder / f"{key}.wav")
        write_wav(wav, a, SR)
        line_audio[key] = (start[key] + cut, to_16k(wav, str(folder / f"{key}_16k.wav"))[int(round(cut * 16000)):])
    onset, offset, matched, coverage, heard = per_line_timing(model, lines, line_audio)
    expected = [t for ln in lines for t in ln["tokens"]]
    if coverage < 0.95:
        raise SystemExit(f"alignment coverage {coverage:.3f} < 0.95; the narration was not heard reliably: "
                         f"{[t for t, m in zip(expected, matched) if not m]}")
    return {"mix": mix_lines(lines, clips, start), "start": start, "audible": audible, "expected": expected,
            "end": {k: start[k] + len(a) / SR for k, a in clips.items()},
            "onset": onset, "offset": offset, "matched": matched, "coverage": round(coverage, 4),
            "heard_word_match": round(token_match(expected, [h[0] for h in heard]), 4)}


# ----------------------------------------------------------------------------- script and timing


def load_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def banned_phrases(texts: list) -> list:
    """Owner rule: no "Pick A, B or C" and no countdown, spoken or written."""
    return [x for x in texts if BANNED.search(x)]


def correct_option(e: dict) -> dict:
    return next(o for o in e["options"] if o["letter"] == e["correct"])


def question_lines(number: int, e: dict, hook: str = None, closing: str = None) -> list:
    """Spoken lines in order: (hook), question with its options, wrong options one by one, answer, reason, (closing)."""
    spoken = " ".join(f"{o['letter']}. {o['text']}." for o in e["options"])
    rows = [("hook", hook),
            ("question", f"Question {num_to_words(number)}. {HEADLINE} {spoken}"),
            ("explain", e["explainText"]),
            ("answer", f"The answer is {e['correct']}. {correct_option(e)['text']}."),
            ("answer_explain", e["answerExplain"]),
            ("closing", closing)]
    lines = [{"key": k, "text": text, "tokens": normalize_words(text)} for k, text in rows if text]
    bad = banned_phrases([ln["text"] for ln in lines])
    if bad:
        raise SystemExit(f"Yasakli ifade (secim cagrisi ya da geri sayim): {bad}")
    return lines


# Silence after each spoken line (s). The only wait before the first elimination is BREATH_SECONDS.
GAP_AFTER = {"hook": 0.35, "question": BREATH_SECONDS, "explain": 0.5, "answer": 0.3, "answer_explain": 0.8, "closing": 0.0}


def plan_times(lines: list, durations: dict, lead: float) -> dict:
    """Planned start of each line (s). Used only to place the clips; screen timing uses measured onsets."""
    start, t = {}, lead
    for ln in lines:
        start[ln["key"]] = t
        t += durations[ln["key"]] + GAP_AFTER[ln["key"]]
    start["_end"] = t
    return start


def mix_lines(lines: list, clips: dict, start: dict) -> np.ndarray:
    mix = np.zeros(int((start["_end"] + TAIL_SECONDS) * SR), dtype=np.float32)
    for ln in lines:
        s = int(round(start[ln["key"]] * SR))
        a = clips[ln["key"]]
        mix[s:s + len(a)] += a
    return mix


def align(expected: list, hyp: list):
    """Map each expected token to its heard onset/offset. Returns (onset, offset, matched flags, coverage)."""
    sm = difflib.SequenceMatcher(None, canon(expected), canon([h[0] for h in hyp]), autojunk=False)
    n = len(expected)
    onset = [None] * n
    offset = [None] * n
    matched = [False] * n
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            i, j = blk.a + k, blk.b + k
            onset[i] = hyp[j][1]
            offset[i] = hyp[j][2]
            matched[i] = True
    # Unmatched tokens: interpolate between matched neighbours (flagged, so QC can see them).
    known = [i for i in range(n) if matched[i]]
    for i in range(n):
        if matched[i]:
            continue
        prev = [p for p in known if p < i]
        nxt = [p for p in known if p > i]
        if prev and nxt:
            p, q_ = prev[-1], nxt[0]
            frac = (i - p) / (q_ - p)
            onset[i] = onset[p] + (onset[q_] - onset[p]) * frac
            offset[i] = onset[i] + 0.25
        elif prev:
            onset[i] = onset[prev[-1]] + 0.3 * (i - prev[-1])
            offset[i] = onset[i] + 0.25
        elif nxt:
            onset[i] = max(0.0, onset[nxt[0]] - 0.3 * (nxt[0] - i))
            offset[i] = onset[i] + 0.25
        else:
            onset[i] = 0.0
            offset[i] = 0.25
    coverage = sum(matched) / n if n else 0.0
    return onset, offset, matched, coverage


def line_token_start(lines: list, key: str) -> int:
    """Global index (in the flattened token stream) of the first token of spoken line `key`."""
    g = 0
    for ln in lines:
        if ln["key"] == key:
            return g
        g += len(ln["tokens"])
    raise KeyError(key)


def energy_bursts(a: np.ndarray, sr: int, thr: float = 0.01, frame: float = 0.01) -> list:
    """Start times (s) of every sound burst in a mono signal (RMS over `frame` seconds above `thr`)."""
    n = int(frame * sr)
    m = len(a) // n
    rms = np.sqrt((a[: m * n].reshape(m, n) ** 2).mean(axis=1))
    on = rms > thr
    starts = [k * frame for k in range(m) if on[k] and (k == 0 or not on[k - 1])]
    return starts


def letter_onsets_from_audio(a48: np.ndarray, letter_at: list, words_at: list) -> list:
    """Answer letter onsets from audio energy: the last energy burst that starts 0.2..0.7 s before the answer's first
    word. The gap matters: the answer's own burst starts at or just before its whisper onset (Q33 'Hill' burst at
    10.60 s was taken as the letter with a 0.05 s gap), while the spoken letter is followed by a pause of ~0.3 s
    (Q14 'A' 6.91 s -> 'Do' 7.20 s; Q33 'C' 10.28 s -> 'Hill' 10.60 s). Falls back to whisper if no burst is there."""
    out = []
    for i, ws in enumerate(words_at):
        w0 = ws[0]["at"]
        lo, hi = max(0.0, w0 - 0.7), w0 - 0.2
        i0, i1 = int(lo * SR), int(hi * SR)
        starts = [lo + s for s in energy_bursts(a48[i0:i1], SR)] if i1 > i0 else []
        out.append(round(starts[-1], 3) if starts else letter_at[i])
    return out


def spoken_events(lines: list, onset, offset, matched) -> dict:
    """The on-screen events of one question, from its aligned token stream."""
    first, g = {}, 0
    for ln in lines:
        first[ln["key"]] = g
        g += len(ln["tokens"])
    tokens = {ln["key"]: ln["tokens"] for ln in lines}
    ex0 = first["explain"]
    strikes = []
    for k, tok in enumerate(tokens["explain"][:-1]):
        # A strike is "Not A", "Not B" or "Not C" only. Option wording such as "do not pass" must not count.
        if tok == "not" and tokens["explain"][k + 1] in ("a", "b", "c"):
            strikes.append({"letter": tokens["explain"][k + 1].upper(), "at": round(float(onset[ex0 + k]), 3)})
    reveal = first["answer"] + tokens["answer"].index("is") + 1
    return {
        "counterAt": round(float(onset[first["question"]]), 3),
        "optionsEnd": round(float(offset[ex0 - 1]), 3),
        "explainStart": round(float(onset[ex0]), 3),
        "explainEnd": round(float(offset[ex0 + len(tokens["explain"]) - 1]), 3),
        "strikes": strikes,
        "answerStartAt": round(float(onset[first["answer"]]), 3),
        "answerAt": round(float(onset[reveal]), 3),
        "endAt": round(float(offset[g - 1]), 3),
        "matched": {"question": bool(matched[first["question"]]), "explain": bool(matched[ex0]),
                    "answer_letter": bool(matched[reveal]), "end": bool(matched[g - 1])},
    }


def base_timeline(lines: list, e: dict, onset, offset, matched, a48: np.ndarray) -> tuple:
    """Timeline fields shared by the long video and the Short. Returns (timeline, matched flags of the events)."""
    ev = spoken_events(lines, onset, offset, matched)
    flags = ev.pop("matched")
    letter_at, words_at = option_timing(lines, e["options"], onset)
    answer_text = next(ln["text"] for ln in lines if ln["key"] == "answer")
    return {
        **ev,
        "optionAt": [round(x, 3) for x in letter_onsets_from_audio(a48, letter_at, words_at)],
        "optionWords": words_at,
        "headlineWords": phrase_onsets(lines, "question", HEADLINE, onset),
        "explainText": e["explainText"],
        "explainWords": word_onsets(lines, "explain", e["explainText"], onset),
        "answerText": answer_text,
        "answerWords": word_onsets(lines, "answer", answer_text, onset),
        "answerExplain": e["answerExplain"],
        "answerExplainWords": word_onsets(lines, "answer_explain", e["answerExplain"], onset),
    }, flags


def timeline_problems(tl: dict, correct: str) -> list:
    """Question, options, wrong options one by one, correct answer last; no wait in between."""
    strikes = tl["strikes"]
    seq = [("question", tl["counterAt"]), *zip("ABC", tl["optionAt"]), ("explain", tl["explainStart"]),
           ("answer", tl["answerAt"]), ("end", tl["endAt"])]
    if tl.get("hookWords"):
        seq.insert(0, ("hook", tl["hookWords"][-1]["at"]))
    if tl.get("closingAt") is not None:
        seq.insert(-1, ("closing", tl["closingAt"]))
    out = [f"order wrong: {a} then {b}" for (a, x), (b, y) in zip(seq, seq[1:]) if not y > x]
    if sorted(s["letter"] for s in strikes) != sorted(set("ABC") - {correct}):
        out.append(f"eliminated options {[s['letter'] for s in strikes]}, correct is {correct}")
    if any(b["at"] <= a["at"] for a, b in zip(strikes, strikes[1:])):
        out.append("options are not eliminated one after another")
    if any(not tl["explainStart"] - 1e-6 <= s["at"] < tl["answerStartAt"] for s in strikes):
        out.append("an elimination is outside the explanation")
    wait = tl["explainStart"] - tl["optionsEnd"]
    if wait > MAX_WAIT_SECONDS:
        out.append(f"silent wait of {wait:.2f} s before the first elimination")
    return out


def speech_lengths(lines: list, v: dict) -> list:
    """(words, seconds of its voice clip) of every spoken line. The pauses between the lines do not count."""
    return [(len(ln["tokens"]), v["end"][ln["key"]] - v["start"][ln["key"]]) for ln in lines]


def voice_record(speech: list, rate: str) -> dict:
    """Voice entry of the review receipt. production_gate.py compares it with the limits in voice_config.json."""
    mean = round(sum(n for n, _ in speech) / sum(s for _, s in speech) * 60, 1)
    top = round(max(n / s * 60 for n, s in speech), 1)
    if not SETTINGS["mean_wpm_min"] <= mean <= SETTINGS["mean_wpm_max"] or top > SETTINGS["line_wpm_max"]:
        print(f"UYARI: konusma hizi dakikada {mean} sozcuk (en hizli satir {top}); voice_config.json siniri "
              f"{SETTINGS['mean_wpm_min']}-{SETTINGS['mean_wpm_max']}, satir {SETTINGS['line_wpm_max']}. "
              "Bu sinir ya da ses hizi yeniden onaylanmadan tam render acilmaz.")
    return {"model": DEFAULT_VOICE, "rate": rate, "backend": tts_backend(), "mean_wpm": mean, "max_wpm": top}


def display_onsets(tokens: list, g0: int, text: str, onset, start: int = 0):
    """Each displayed word of `text` with the onset of its first spoken token.

    tokens: normalized tokens of one spoken line; g0: that line's global index; start: where the text begins.
    Returns (words, index after the text). A displayed word can be several tokens ("10" is "ten").
    """
    out, idx = [], start
    for w in text.split():
        n = len(normalize_words(w))
        at = float(onset[g0 + idx]) if n else (out[-1]["at"] if out else float(onset[g0 + start]))
        out.append({"text": w, "at": round(at, 3)})
        idx += n
    return out, idx


def word_onsets(lines: list, key: str, text: str, onset) -> list:
    """Word onsets for a whole spoken line. Stops (SystemExit) if the text and the narration differ."""
    ln = lines[[l["key"] for l in lines].index(key)]
    g0 = line_token_start(lines, key)
    words, idx = display_onsets(ln["tokens"], g0, text, onset, 0)
    if idx != len(ln["tokens"]):
        raise SystemExit(f"word onsets: line '{key}' shows {idx} spoken tokens but was spoken as "
                         f"{len(ln['tokens'])}; the displayed text and the narration differ")
    return words


def phrase_onsets(lines: list, key: str, phrase: str, onset) -> list:
    """Word onsets of a phrase inside a spoken line (the headline inside the question line)."""
    ln = lines[[l["key"] for l in lines].index(key)]
    g0 = line_token_start(lines, key)
    ptok = normalize_words(phrase)
    toks = ln["tokens"]
    for k in range(len(toks) - len(ptok) + 1):
        if toks[k:k + len(ptok)] == ptok:
            words, idx = display_onsets(toks, g0, phrase, onset, k)
            return words
    raise SystemExit(f"phrase '{phrase}' is not in the spoken line '{key}'")


def option_timing(lines: list, options: list, onset):
    """Per answer: the onset of its letter ("A.") and the onset of each word of its text, in spoken order."""
    ln = lines[[l["key"] for l in lines].index("question")]
    toks = ln["tokens"]
    g0 = line_token_start(lines, "question")
    letter_at, words_at, cursor = [], [], 0
    for o in options:
        letter = o["letter"].lower()
        otok = normalize_words(o["text"])
        found = None
        for k in range(cursor, len(toks) - len(otok)):
            if toks[k] == letter and toks[k + 1:k + 1 + len(otok)] == otok:
                found = k
                break
        if found is None:
            raise SystemExit(f"answer {o['letter']} '{o['text']}' is not spoken as 'letter, text' in the question line")
        letter_at.append(float(onset[g0 + found]))
        words, cursor = display_onsets(toks, g0, o["text"], onset, found + 1)
        words_at.append(words)
    return letter_at, words_at


# ----------------------------------------------------------------------------- checks on the finished audio or MP4


def line_record(lines: list, v: dict) -> dict:
    """Per spoken line, the planned word onsets and the span of its clip: what measure_sync() checks later."""
    out, g = {}, 0
    for ln in lines:
        n = len(ln["tokens"])
        out[ln["key"]] = {"text": ln["text"], "onsets": [round(float(x), 3) for x in v["onset"][g:g + n]],
                          "audible": round(v["audible"][ln["key"]], 3), "end": round(v["end"][ln["key"]], 3)}
        g += n
    return out


MEASURE_LEAD = 0.15         # s before a line's planned first sound; shorter than every pause between lines


def measure_sync(media: str, spans: list, model, folder: Path) -> tuple:
    """Word timing measured again on the finished track or MP4 and compared with the planned onsets.

    spans: [{"question", "line", "record" (line_record), "base" (s)}]. Each line is cut from the media at its planned
    place and transcribed alone, so a shifted or missing line shows as late or unheard words. Returns (report, a48, {question: (onset, offset, matched)})."""
    folder.mkdir(parents=True, exist_ok=True)
    wav48 = str(folder / "olcum_48k.wav")
    ffmpeg("-i", media, "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", wav48)
    a48, _ = read_wav(wav48)
    a16 = to_16k(wav48, str(folder / "olcum_16k.wav"))
    tokens, per_question = [], {}
    for span in spans:
        rec, base = span["record"], span["base"]
        t0 = max(0.0, base + rec["audible"] - MEASURE_LEAD)
        hyp = hyp_tokens(transcribe_words(model, a16[int(t0 * 16000):int((base + rec["end"] + 0.15) * 16000)]))
        words = normalize_words(rec["text"])
        on, off, matched, _ = align(words, hyp)
        q = per_question.setdefault(span["question"], ([], [], []))
        for store, values in zip(q, ([t0 + x - base for x in on], [t0 + x - base for x in off], matched)):
            store.extend(values)
        for k, word in enumerate(words):
            planned, heard = base + rec["onsets"][k], (t0 + on[k] if matched[k] else None)
            tokens.append({"question": span["question"], "line": span["line"], "word_index": k, "word": word,
                           "planned_s": round(planned, 3), "asr_s": None if heard is None else round(heard, 3),
                           "delta_s": None if heard is None else round(abs(heard - planned), 3)})
    deltas = [x["delta_s"] for x in tokens if x["delta_s"] is not None]
    report = {"media": os.path.basename(media), "tokens_expected": len(tokens), "tokens_heard": len(deltas),
              "limit_s": SYNC_TOLERANCE, "worst_s": max(deltas, default=None),
              "outliers": [x for x in tokens if x["delta_s"] is not None and x["delta_s"] > SYNC_TOLERANCE],
              "unmatched_tokens": [x for x in tokens if x["delta_s"] is None]}
    return report, a48, per_question


def qc_stereo_peak(mp4: str):
    """Sample peak and full-scale count per channel of the stereo track (no downmix)."""
    import av
    c = av.open(mp4)
    a = c.streams.audio[0]
    rs = av.AudioResampler(format="flt", layout="stereo", rate=48000)
    peak, n_full = 0.0, 0
    for frame in c.decode(a):
        for rf in rs.resample(frame):
            x = np.abs(rf.to_ndarray().astype(np.float32))
            peak = max(peak, float(x.max()))
            n_full += int(np.sum(x >= 0.999))
    for rf in rs.resample(None) or []:
        x = np.abs(rf.to_ndarray().astype(np.float32))
        peak = max(peak, float(x.max()))
        n_full += int(np.sum(x >= 0.999))
    c.close()
    return peak, n_full


def qc_probe(mp4: str) -> dict:
    import av
    c = av.open(mp4)
    v = c.streams.video[0]
    info = {
        "container": c.format.name,
        "duration_s": round(float(c.duration) / av.time_base, 3) if c.duration else None,
        "video_codec": v.codec_context.name,
        "width": v.codec_context.width,
        "height": v.codec_context.height,
        "fps": round(float(v.average_rate), 3) if v.average_rate else None,
        "audio_streams": len(c.streams.audio),
    }
    if c.streams.audio:
        a = c.streams.audio[0]
        info.update({"audio_codec": a.codec_context.name, "audio_channels": a.channels,
                     "audio_rate": a.rate})
    c.close()
    return info


def container_checks(mp4: str, width: int, height: int, seconds: float) -> dict:
    """name -> (ok, detail): size, frame rate, audio, length, loudness and clipping of a finished MP4."""
    info, loud = qc_probe(mp4), measure_loudnorm(mp4)
    peak, full = qc_stereo_peak(mp4) if info["audio_streams"] else (0.0, 0)
    return {
        f"video {width}x{height}": (info["width"] == width and info["height"] == height, f"{info['width']}x{info['height']}"),
        "30 fps": (info["fps"] is not None and abs(info["fps"] - FPS) < 0.01, info["fps"]),
        "h264 + aac": (info["video_codec"] == "h264" and info.get("audio_codec") == "aac",
                       f"{info['video_codec']} {info.get('audio_codec')}"),
        "length matches the props": (abs((info["duration_s"] or 0) - seconds) < 0.5, f"{info['duration_s']} s, plan {seconds:.2f} s"),
        "loudness -16..-14 LUFS": (-16.0 <= loud["input_i"] <= -14.0, loud["input_i"]),
        "true peak <= -1 dBTP": (loud["input_tp"] <= -1.0, loud["input_tp"]),
        "no clipping": (full == 0 and 0 < peak < 0.999, f"peak {peak:.3f}, full-scale samples {full}"),
    }


def sync_checks(report: dict) -> dict:
    missed = len(report["unmatched_tokens"]) / max(report["tokens_expected"], 1)
    return {
        f"word sync <= {SYNC_TOLERANCE:.2f} s": (report["tokens_heard"] > 0 and not report["outliers"],
                                                 f"worst {report['worst_s']} s, {len(report['outliers'])} over"),
        "heard words >= 98%": (missed <= 0.02, f"{len(report['unmatched_tokens'])} of {report['tokens_expected']} not heard"),
    }


def finish_qc(mp4: Path, checks: dict, report: dict, out_json: Path) -> int:
    """Write and print the result. A failed MP4 is renamed, so that it cannot be taken for a finished one."""
    passed = all(ok for ok, _ in checks.values())
    write_json(out_json, {"file": mp4.name, "passed": passed, "word_sync": report,
                          "checks": [{"check": k, "ok": bool(ok), "detail": str(d)} for k, (ok, d) in checks.items()]})
    for k, (ok, d) in checks.items():
        print(f"  {'OK  ' if ok else 'FAIL'} {k}: {d}")
    if not passed:
        bad = mp4.with_name(mp4.stem + "_KALDI" + mp4.suffix)
        os.replace(mp4, bad)
        print(f"KONTROL KALDI: dosya {bad.name} adina tasindi, yayinlanmaz.")
    return 0 if passed else 1


# ----------------------------------------------------------------------------- content, Remotion, checks


def load_content(path: str, limit: int = 0) -> dict:
    """A question file: {"questions": [...]}. Same shape for long videos and Shorts (README)."""
    data = load_json(path)
    if not data.get("questions"):
        raise SystemExit(f"soru yok: {path}")
    if limit:
        data["questions"] = data["questions"][:limit]
    return data


def remotion(command: str, *args) -> None:
    npx = shutil.which("npx")
    if not npx or not (HERE / "node_modules").is_dir():
        raise SystemExit("Once bu klasorde bir kez: npm install")
    subprocess.run([npx, "remotion", command, "src/index.ts", *map(str, args), "--log=error"], cwd=HERE, check=True)


def stills(composition: str, props: Path, out_dir: Path, shots: list) -> None:
    """shots: (name, second). Sample frames for the sample_ok stage, before any full render."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, second in shots:
        png = out_dir / f"{name}.png"
        remotion("still", composition, png, f"--props={props}", f"--frame={int(round(second * FPS))}")
        print("ornek kare:", png)


def sample_moments(tl: dict) -> list:
    """Options on screen, last wrong option eliminated, correct answer shown."""
    return [("1_siklar", tl["explainStart"] - 0.1), ("2_eleme", tl["answerStartAt"] - 0.1), ("3_cevap", tl["endAt"] - 0.1)]


def verify_template(props: Path) -> bool:
    """checks/verify_template.mjs runs the model the composition draws with, over every frame of the props."""
    proc = subprocess.run(["node", "--no-warnings", str(HERE / "checks" / "verify_template.mjs"), str(props)], cwd=HERE,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((proc.stdout + proc.stderr).strip())
    return proc.returncode == 0


def write_json(path, data) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
