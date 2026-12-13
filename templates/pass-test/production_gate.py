"""Require evidence from the current inputs before rendering PASS TEST media.

The builders write a receipt draft (render_evidence.json) with the hashes and the measured numbers filled in and every
review gate closed. Reviewers open the gates by hand; a render starts only when all of them are open and nothing
changed since. PT_VISUAL_SPEC can point to another visual specification than the channel's KURALLAR.md.
"""

import hashlib
import json
import os
from pathlib import Path
from voice_config import PATH as VOICE_CONFIG, SETTINGS, require_approved_voice

PROJECT = Path(__file__).resolve().parent
VISUAL_SPEC = Path(os.environ.get("PT_VISUAL_SPEC") or PROJECT.parent.parent / "channels" / "pass-test-us" / "KURALLAR.md")
TEMPLATES = {"PassTestLong": "PassTestLong.tsx", "PassTestQuestion": "PassTestQuestion.tsx"}
GATES = ("content", "visual", "template", "audio_listening")
# whisper_alignment: every spoken line of the finished track transcribed on its own (pt_common.measure_sync)
SYNC_METHODS = ("forced_alignment", "whisper_alignment")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def bound_files(props_path, audio_path, content_path, composition) -> dict:
    files = {
        "props": Path(props_path), "audio": Path(audio_path), "question_source": Path(content_path),
        "composition_root": PROJECT / "src" / "Root.tsx", "question_model": PROJECT / "src" / "questionModel.ts",
        "template": PROJECT / "src" / TEMPLATES[composition],
        "voice_config": VOICE_CONFIG, "visual_spec": VISUAL_SPEC,
    }
    if composition == "PassTestLong":
        files["approved_neon_reference"] = PROJECT / "public" / "pass-test-approved-neon.png"
    return files


def write_receipt_draft(path, props_path, audio_path, content_path, composition, report_path, voice) -> None:
    """The receipt with everything a machine can fill in. The review gates stay closed until people open them."""
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    hashes = {k: digest(p) for k, p in bound_files(props_path, audio_path, content_path, composition).items()}
    closed = {"passed": False, "evidence": ""}
    receipt = {
        "composition": composition,
        "sha256": {**hashes, "asr_report": digest(report_path)},
        "gates": {name: dict(closed) for name in GATES},
        "voice": voice,
        "sync": {
            "method": "whisper_alignment", "asr_report": Path(report_path).name,
            "expected_tokens": report["tokens_expected"],
            "verified_tokens": report["tokens_heard"] - len(report["outliers"]),
            "unresolved_tokens": len(report["unmatched_tokens"]), "over_limit_count": len(report["outliers"]),
            "max_delta_s": report["worst_s"],
        },
    }
    receipt["gates"]["template"]["reviewers"] = {"Codex": dict(closed), "Claude": dict(closed)}
    Path(path).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def verify_sync_adjudication(report, adjudication):
    """Require one measured decision for each ASR exception in the current report."""
    def key(row):
        return tuple(row[field] for field in ("question", "line", "word_index", "word"))

    expected = report["outliers"] + report["unmatched_tokens"]
    decisions = adjudication["kararlar"]
    indexed = {key(row): row for row in decisions}
    if len(indexed) != len(decisions) or {key(row) for row in expected} != set(indexed):
        raise ValueError("ASR exceptions do not match the adjudication")
    threshold = adjudication["esik_dB"]
    for row in expected:
        decision = indexed[key(row)]
        asr = row["asr_s"]
        reported_asr = decision["asr_s"]
        matching_asr = (asr is None and reported_asr is None) or (
            asr is not None and reported_asr is not None and abs(asr - reported_asr) < .001
        )
        speech_db = max(decision["energy_db_at_planned"], row.get("onset_window_energy_db", float("-inf")))
        if (
            row["planned_s"] != decision["planned_s"] or not matching_asr
            or abs(row["planned_s"] - decision["clip_alignment_s"]) > 0.30
            or speech_db < threshold
        ):
            raise ValueError(f"ASR exception lacks timing evidence: {key(row)}")
        code = decision["verdict_code"]
        if row["asr_s"] is None:
            accepted = code == "asr_yok_ok"
        else:
            accepted = code == "belirsiz" or (
                code == "final_dogru" and decision["energy_db_at_asr"] < threshold
            )
        if not accepted:
            raise ValueError(f"ASR exception is unresolved: {key(row)}")
    return max((abs(row["planned_s"] - row["clip_alignment_s"]) for row in decisions), default=0)


def require_render_evidence(receipt_path, props_path, audio_path, content_path, composition, expected_tokens):
    """Validate a review receipt against the precise props, audio, questions and template."""
    if not receipt_path:
        raise SystemExit("Render blocked: --render-evidence must point to the current review receipt.")
    try:
        receipt = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
        files = bound_files(props_path, audio_path, content_path, composition)
        for key, path in files.items():
            if receipt["sha256"].get(key) != digest(path):
                raise ValueError(f"{key} changed; review the current version")
        if receipt["composition"] != composition:
            raise ValueError("composition mismatch")
        for name in GATES:
            gate = receipt["gates"][name]
            if gate["passed"] is not True or not gate["evidence"].strip():
                raise ValueError(f"{name} gate is open")
        reviewers = receipt["gates"]["template"]["reviewers"]
        for name in ("Codex", "Claude"):
            if reviewers[name]["passed"] is not True or not reviewers[name]["evidence"].strip():
                raise ValueError(f"{name} has not approved the current visual specification")
        voice = receipt["voice"]
        require_approved_voice(voice["model"], voice["rate"])
        if (
            not SETTINGS["mean_wpm_min"] <= voice["mean_wpm"] <= SETTINGS["mean_wpm_max"]
            or not voice["mean_wpm"] <= voice["max_wpm"] <= SETTINGS["line_wpm_max"]
        ):
            raise ValueError(f"speech rate {voice['mean_wpm']} (fastest line {voice['max_wpm']}) is outside the limits in voice_config.json")
        timing = receipt["sync"]
        report_path = Path(receipt_path).parent / timing["asr_report"]
        if digest(report_path) != receipt["sha256"]["asr_report"]:
            raise ValueError("ASR report changed")
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if report["tokens_expected"] != expected_tokens:
            raise ValueError("ASR report does not cover the current token count")
        if report["outliers"] or report["unmatched_tokens"]:
            decisions_path = Path(receipt_path).parent / timing["adjudication"]
            if digest(decisions_path) != receipt["sha256"]["adjudication"]:
                raise ValueError("ASR adjudication changed")
            verify_sync_adjudication(report, json.loads(decisions_path.read_text(encoding="utf-8")))
        if (
            timing["method"] not in SYNC_METHODS
            or not expected_tokens > 0
            or timing["expected_tokens"] != expected_tokens
            or timing["verified_tokens"] != expected_tokens
            or timing["unresolved_tokens"] != 0
            or timing["over_limit_count"] != 0
            or not 0 <= timing["max_delta_s"] <= 0.30
        ):
            raise ValueError("word timing gate is open")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise SystemExit(f"Render blocked: {exc}") from exc
