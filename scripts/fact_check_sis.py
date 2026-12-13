#!/usr/bin/env python3
"""Five-reviewer question check for the pass-test channels (wraps the owner's rules; core is not edited).

Every question needs options, an answer and an explanation. Reviewers get the official handbook
passages, not just a link. PASS needs `--min-reviewers` distinct reviewers who all answer Supported.

  1) python scripts/fact_check_sis.py --input q.json --handbook dl-7.pdf --export prompt.txt
  2) paste prompt.txt into each free AI, save each JSON reply to a file
  3) python scripts/fact_check_sis.py --input q.json --handbook dl-7.pdf --run-gemini \
       --import chatgpt=a.json --import grok=b.json --import deepseek=c.json --import perplexity=d.json \
       --out-report data_ok.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "state" / "published_questions.json"


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", str(text).lower()).strip()


def fingerprint(q: dict) -> str:
    # Reordering options must not make a repeated question look new.
    base = norm(q["prompt"]) + "|" + "|".join(sorted(norm(o) for o in q["options"]))
    return hashlib.sha256(base.encode()).hexdigest()


def load_questions(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    items = data["questions"] if isinstance(data, dict) else data
    questions, problems, seen = [], [], set()
    for i, q in enumerate(items, 1):
        qid = str(q.get("id") or f"Q{i}")
        q = dict(q)
        # channels/<kanal>/sorular/*.json stores the answer as a 0-based index.
        index, raw_options = q.get("answer_index"), q.get("options") or []
        if not q.get("answer") and isinstance(index, int) and 0 <= index < len(raw_options):
            q["answer"] = raw_options[index]
        # The spoken reasons for wrong options are reviewed together with the explanation.
        reasons = q.get("wrong_reasons") or {}
        if reasons and q.get("explanation"):
            spoken = " ".join(f"[{'ABCDEF'[int(k)]}] {v}" for k, v in sorted(reasons.items()))
            q["explanation"] = f"{q['explanation']} Why the others are wrong: {spoken}"
        q = {"id": qid, "prompt": str(q.get("prompt") or q.get("question") or "").strip(),
             "options": [str(o).strip() for o in q.get("options") or []],
             "answer": str(q.get("answer") or "").strip(),
             "explanation": str(q.get("explanation") or "").strip()}
        for field in ("prompt", "answer", "explanation"):
            if not q[field]:
                problems.append(f"{qid}: {field} bos")
        if len(q["options"]) < 2 or len({norm(o) for o in q["options"]}) != len(q["options"]):
            problems.append(f"{qid}: siklar eksik veya tekrarli")
        elif q["answer"] and norm(q["answer"]) not in {norm(o) for o in q["options"]} and q["answer"].upper() not in "ABCD"[: len(q["options"])]:
            problems.append(f"{qid}: cevap siklarda yok")
        if q["prompt"] and q["options"]:
            fp = fingerprint(q)
            if fp in seen:
                problems.append(f"{qid}: listede tekrar")
            seen.add(fp)
        questions.append(q)
    if not questions:
        problems.append("soru yok")
    if REGISTRY.is_file():
        used = set(json.loads(REGISTRY.read_text(encoding="utf-8")).get("fingerprints", []))
        problems += [f"{q['id']}: daha once yayinlandi" for q in questions if q["options"] and fingerprint(q) in used]
    if problems:
        raise ValueError("; ".join(problems))
    return questions


def handbook_chunks(path: Path) -> list[str]:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        pages = [f"[page {n}] {p.extract_text() or ''}" for n, p in enumerate(PdfReader(str(path)).pages, 1)]
    else:
        text = path.read_text(encoding="utf-8-sig")
        pages = [text[i : i + 2500] for i in range(0, len(text), 2500)]
    chunks = [p for p in pages if len(p.strip()) > 80]
    if not chunks:
        raise ValueError("El kitabindan metin okunamadi (taranmis PDF olabilir).")
    return chunks


def passages(q: dict, chunks: list[str], top: int = 2) -> list[str]:
    words = {w for w in norm(" ".join([q["prompt"], q["explanation"], *q["options"]])).split() if len(w) > 3}
    scored = sorted(chunks, key=lambda c: -len(words & set(norm(c).split())))
    return [c[:3000] for c in scored[:top]]


def build_prompt(questions: list[dict], chunks: list[str], sources: list[dict]) -> str:
    out = [
        "You are auditing exam questions against the official handbook. For EVERY question check: the question, "
        "every option (exactly one correct), the marked answer and the explanation. Use the excerpts; if they do not "
        "settle it, answer Unverifiable. Quote the handbook words as evidence.",
        'Return ONLY JSON: {"results":[{"id":"Q1","verdict":"Supported|Contradicted|Unverifiable","reason":"...","evidence":"..."}]}',
        "Official sources: " + "; ".join(f"{s.get('name')} ({s.get('edition_date')}) {s.get('url')}" for s in sources),
    ]
    for q in questions:
        out.append(f"\n[{q['id']}] {q['prompt']}\nOptions: {q['options']}\nAnswer: {q['answer']}\nExplanation: {q['explanation']}")
        out += [f"Excerpt: {p}" for p in passages(q, chunks)]
    return "\n".join(out)


def parse_results(text: str) -> dict[str, dict]:
    cleaned = re.sub(r"```(?:json)?", "", text)
    data, _ = json.JSONDecoder().raw_decode(cleaned, cleaned.index("{"))
    return {str(r.get("id")): r for r in data.get("results", [])}


def ask_gemini(prompt: str) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY yok")
    model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])


# OpenAI-compatible free tiers: set <NAME>_API_KEY and <NAME>_MODEL in the environment.
APIS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "mistral": "https://api.mistral.ai/v1",
    "cerebras": "https://api.cerebras.ai/v1",
}


def ask_openai_style(name: str, prompt: str) -> str:
    key = os.environ.get(f"{name.upper()}_API_KEY")
    model = os.environ.get(f"{name.upper()}_MODEL")
    if not key or not model:
        raise RuntimeError(f"{name.upper()}_API_KEY veya {name.upper()}_MODEL yok")
    req = urllib.request.Request(
        f"{APIS[name]}/chat/completions",
        data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}", "User-Agent": "studio-check"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.load(resp)["choices"][0]["message"]["content"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--handbook", type=Path, required=True, help="Official handbook (PDF or text) downloaded locally")
    ap.add_argument("--channel", type=Path)
    ap.add_argument("--export", type=Path, help="Write the reviewer prompt and stop")
    ap.add_argument("--import", dest="imports", action="append", default=[], metavar="NAME=FILE")
    ap.add_argument("--run-gemini", action="store_true")
    ap.add_argument("--api", action="append", default=[], choices=sorted(APIS), help="Call a free-tier API reviewer")
    ap.add_argument("--min-reviewers", type=int, default=5)
    ap.add_argument("--out-report", type=Path)
    a = ap.parse_args()
    try:
        questions = load_questions(a.input)
        chunks = handbook_chunks(a.handbook)
        sources = json.loads(a.channel.read_text(encoding="utf-8-sig"))["official_sources"] if a.channel else []
        prompt = build_prompt(questions, chunks, sources)
        if a.export:
            a.export.write_text(prompt, encoding="utf-8")
            print(f"Teftis metni yazildi: {a.export} ({len(questions)} soru)")
            return 0
        reviews: dict[str, dict] = {}
        raw: dict[str, str] = {}
        for spec in a.imports:
            name, _, file = spec.partition("=")
            raw[name.strip().lower()] = Path(file).read_text(encoding="utf-8-sig")
        if a.run_gemini:
            raw["gemini"] = ask_gemini(prompt)
        for name in a.api:
            raw[name] = ask_openai_style(name, prompt)
        reviews = {name: parse_results(text) for name, text in raw.items()}
    except (ValueError, KeyError, OSError, RuntimeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2

    failures = []
    if len(reviews) < a.min_reviewers:
        failures.append(f"teftisci sayisi {len(reviews)}/{a.min_reviewers}: {sorted(reviews)}")
    for q in questions:
        for name, result in reviews.items():
            row = result.get(q["id"]) or {}
            if str(row.get("verdict", "")).strip().lower() != "supported":
                failures.append(f"{name} -> {q['id']}: {row.get('verdict', 'cevap yok')} {row.get('reason', '')}")
    report = {
        "verdict": "FAIL" if failures else "PASS", "passed": not failures,
        "input_sha256": hashlib.sha256(a.input.read_bytes()).hexdigest(),
        "handbook_sha256": hashlib.sha256(a.handbook.read_bytes()).hexdigest(),
        "question_count": len(questions), "reviewers": sorted(reviews), "reviews": reviews, "raw_replies": raw, "failures": failures,
    }
    if a.out_report:
        a.out_report.parent.mkdir(parents=True, exist_ok=True)
        a.out_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{report['verdict']}] {len(questions)} soru, {len(reviews)} teftisci")
    for f in failures:
        print("  " + f)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
