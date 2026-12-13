"""Single voice approval and speed contract for PASS TEST production."""

import json
import re
from pathlib import Path

PATH = Path(__file__).with_name("voice_config.json")
SETTINGS = json.loads(PATH.read_text(encoding="utf-8"))
DEFAULT_VOICE = (SETTINGS["approved"] or {}).get("model", SETTINGS["sample_voice"])
DEFAULT_RATE = (SETTINGS["approved"] or {}).get("rate", SETTINGS["sample_rate"])


def require_approved_voice(model, rate):
    approved = SETTINGS["approved"]
    if not approved or not approved.get("evidence"):
        raise ValueError("PASS TEST voice sample approval is required before full narration.")
    if model != SETTINGS["sample_voice"] or model != approved["model"] or rate != approved["rate"]:
        raise ValueError("Narration must use the approved voice and rate.")
    if not re.fullmatch(r"[+-]?\d+%", rate) or int(rate[:-1]) > 0:
        raise ValueError("PASS TEST narration speed must be 0% or slower.")


def require_approved_long_rates(model):
    approved = SETTINGS["approved"]
    if not approved:
        raise ValueError("PASS TEST voice sample approval is required before full narration.")
    require_approved_voice(model, approved["rate"])
    rates = approved.get("long_rates")
    if not isinstance(rates, dict) or set(rates) != {"question", "intro", "explanation"}:
        raise ValueError("Long narration requires approved question, intro and explanation rates.")
    if rates["question"] != approved["rate"]:
        raise ValueError("The long question rate must match the approved default rate.")
    if any(not isinstance(rate, str) or not re.fullmatch(r"[+-]?[0-9]+%", rate)
           or int(rate[:-1]) > 0 for rate in rates.values()):
        raise ValueError("PASS TEST narration speeds must be 0% or slower.")
    return rates
