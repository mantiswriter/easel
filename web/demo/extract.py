"""Step 1: appointment transcript -> survey v3 intake fields, each with the exact words that support it.

This is the ONLY place the demo uses an LLM. Its output is a draft for the navigator to confirm field by field;
eligibility is decided later by the deterministic rules engine, never by the model.

Two modes:
  live    A model reads the transcript. Claude (Anthropic API) needs the `anthropic` package and credentials
          (`ant auth login` or ANTHROPIC_API_KEY). OpenAI needs the `openai` package and OPENAI_API_KEY.
          Claude is used when its credentials exist; otherwise OpenAI. DEMO_PROVIDER=anthropic|openai forces one.
  saved   For the bundled synthetic transcripts, a saved extraction is used, so the demo runs offline.

Both modes go through verify(): a quote that is not an exact substring of the transcript is dropped and the field
is flagged for confirmation. Synthetic transcripts only; never send real patient data to this demo.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

from fields import FIELDS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BENCH = ROOT / "evals" / "benchmark_unite_us"
import importlib.util

DEFAULT_MODELS = {"anthropic": "claude-opus-5-5", "openai": "gpt-6.2-sol"}


def _has(pkg: str) -> bool:
    return importlib.util.find_spec(pkg) is not None


def _anthropic_ready() -> bool:
    return _has("anthropic") and (bool(os.environ.get("ANTHROPIC_API_KEY"))
                                  or (Path.home() / ".config" / "anthropic").exists())


def _openai_ready() -> bool:
    return _has("openai") and bool(os.environ.get("OPENAI_API_KEY"))


def _provider():
    """Which API live mode uses, or None if no credentials are set up."""
    forced = os.environ.get("DEMO_PROVIDER", "").lower()
    if forced in DEFAULT_MODELS:
        return forced
    if _anthropic_ready():
        return "anthropic"
    if _openai_ready():
        return "openai"
    return None


PROVIDER = _provider()
MODEL = os.environ.get("DEMO_MODEL") or DEFAULT_MODELS.get(PROVIDER or "anthropic")


def _norm(t: str) -> str:
    return t.replace("\r\n", "\n").strip()


def _key(t: str) -> str:
    return hashlib.sha256(_norm(t).encode()).hexdigest()


def load_samples():
    """Bundled synthetic transcripts: the demo case plus the 26 benchmark cases (PR 12)."""
    out = []
    for f in sorted((HERE / "samples").glob("*.json")):
        c = json.loads(f.read_text())
        out.append({"id": c["id"], "place": c["place"], "transcript": c["transcript"], "visit_date": c.get("visit_date"),
                    "fields": {k: {"value": v, "quote": q, "confirm": bool(cf or q is None)} for k, (v, q, cf) in c["fields"].items()}})
    try:
        sys.path.insert(0, str(BENCH))
        from cases_src import CASES  # noqa: E402
        for c in CASES:
            fields = {k: {"value": v, "quote": q, "confirm": bool(cf or q is None)} for k, (v, q, cf) in c["fields"].items()}
            out.append({"id": c["id"], "place": c["place"], "transcript": c["transcript"], "visit_date": "2026-12-04",
                        "fields": fields, "not_in_survey": c.get("extra")})
    except ImportError:
        pass
    return out


def load_picks():
    """The team's synthetic EASEL test cases (samples/easel/): the only transcripts offered in the demo's dropdown.
    Each file holds the conversation only; the case's variables table is kept as `expected` for evals and is never
    sent to the model. A case with a saved `fields` draft also runs offline."""
    out = []
    for f in sorted((HERE / "samples" / "easel").glob("*.json")):
        c = json.loads(f.read_text())
        s = {"id": c["id"], "label": c["label"], "place": c["place"], "transcript": c["transcript"],
             "visit_date": c.get("visit_date"), "staff_role": c.get("staff_role"), "saved": "fields" in c}
        if "fields" in c:
            s["fields"] = {k: {"value": v, "quote": q, "confirm": bool(cf or q is None)} for k, (v, q, cf) in c["fields"].items()}
            s["not_in_survey"] = c.get("not_in_survey")
        out.append(s)
    return out


SAMPLES = load_samples()
PICKS = load_picks()
BY_KEY = {_key(s["transcript"]): s for s in SAMPLES + [p for p in PICKS if p["saved"]]}


def verify(transcript: str, fields: dict) -> dict:
    """Keep only fields we know; drop any quote that is not verbatim in the transcript."""
    out = {}
    for f, v in fields.items():
        if f not in FIELDS:
            continue
        q = v.get("quote") or None
        ok = q is not None and q in transcript
        out[f] = {"value": "" if v.get("value") is None else str(v.get("value")),
                  "quote": q if ok else None,
                  "quote_rejected": q if (q and not ok) else None,
                  "source": "transcript" if ok else "not discussed / chart",
                  "confirm": bool(v.get("confirm")) or not ok}
    return out


SYSTEM = """You turn a SYNTHETIC prenatal or postnatal appointment transcript into intake fields for a Washington State \
benefits navigator. A navigator will confirm every field before it is used, and a rules engine (not you) decides \
eligibility. Rules:
- Only fill a field the transcript supports. Otherwise leave value "" and quote "".
- quote must be copied EXACTLY, character for character, from the transcript (a short span). It is checked by \
substring match; anything paraphrased is thrown away.
- Use the value codes given. Lists are ';'-joined codes. Money is whole US dollars per month. Dates are ISO \
YYYY-MM-DD; compute due_date from gestational weeks and the visit date if needed.
- adults_in_household counts the client. children_ages excludes a baby not yet born.
- help_wanted lists only what the client asked for; needs you only infer go in the screening fields instead.
- specific_help: fill when the client asks, in their own words, for a prenatal doctor, clinic or midwife \
(prenatal_care), breastfeeding, pumping or milk supply help (lactation), or rides to medical appointments \
(medical_rides). Also put the broad code in help_wanted: pregnancy_and_parenting_support for prenatal_care and \
lactation, transportation for medical_rides.
- priority_needs: if the client says one thing comes first and others next, list all of them in that order, not \
only the first.
- community: fill only if the client says they want services for a specific community, in their own words. Never \
infer it from language, name, country, religion or immigration status.
- disability: fill only if the client says they have a disability or are neurodivergent, in their own words. Never \
infer it from a diagnosis, medication, behavior, accommodation or a child's needs. contact_preference: only if they say \
how they'd rather be reached (e.g. texting instead of calls).
- Set confirm true for anything estimated, inferred, computed or sensitive (income, immigration, mental health, disability, safety)."""


def _schema():
    props = {}
    for f, (label, kind, opts) in FIELDS.items():
        desc = label + (". Codes: " + ", ".join(v for v, _ in opts) if opts else "")
        if kind == "many":
            desc += " (';'-joined)"
        if kind == "rank":
            desc += (". help_wanted codes in the order the client ranks them, most important first (';'-joined). Fill ONLY if"
                     " the client says what matters most, with that quote; otherwise leave value and quote empty")
        props[f] = {"type": "object", "description": desc, "additionalProperties": False,
                    "required": ["value", "quote", "confirm"],
                    "properties": {"value": {"type": "string"}, "quote": {"type": "string"}, "confirm": {"type": "boolean"}}}
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


def _user_msg(transcript: str, visit_date: str) -> str:
    return f"Visit date: {visit_date}\n\nTranscript:\n<transcript>\n{transcript}\n</transcript>"


def _anthropic_extract(transcript: str, visit_date: str) -> str:
    import anthropic  # imported here so saved mode needs no package

    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": _schema()}},
        messages=[{"role": "user", "content": _user_msg(transcript, visit_date)}],
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("The model declined this transcript.")
    return next(b.text for b in resp.content if b.type == "text")


def _openai_extract(transcript: str, visit_date: str) -> str:
    import openai  # imported here so saved mode needs no package

    client = openai.OpenAI()
    resp = client.responses.create(
        model=MODEL,
        instructions=SYSTEM,
        input=_user_msg(transcript, visit_date),
        reasoning={"effort": "medium"},
        text={"format": {"type": "json_schema", "name": "intake_fields", "strict": True, "schema": _schema()}},
    )
    for item in resp.output:
        for c in getattr(item, "content", None) or []:
            if c.type == "refusal":
                raise RuntimeError("The model declined this transcript.")
    if resp.status == "incomplete":
        raise RuntimeError("The model's answer was cut off. Try again.")
    return resp.output_text


def live_extract(transcript: str, visit_date: str) -> dict:
    if PROVIDER is None:
        raise LookupError("Live mode needs API access: `ant auth login` or ANTHROPIC_API_KEY for Claude, "
                          "or OPENAI_API_KEY for OpenAI. Then restart the server.")
    text = (_openai_extract if PROVIDER == "openai" else _anthropic_extract)(transcript, visit_date)
    raw = json.loads(text)
    return {f: v for f, v in raw.items() if v.get("value") or v.get("quote")}


def extract(transcript: str, visit_date: str, mode: str = "auto") -> dict:
    transcript = transcript.replace("\r\n", "\n")
    saved = BY_KEY.get(_key(transcript))
    if mode == "saved" or (mode == "auto" and saved):
        if not saved:
            raise LookupError("No saved extraction for this transcript. Edited text needs live mode (Claude or OpenAI API).")
        return {"mode": "saved", "case_id": saved["id"], "model": None,
                "fields": verify(saved["transcript"], saved["fields"]), "not_in_survey": saved.get("not_in_survey")}
    fields = live_extract(transcript, visit_date)
    return {"mode": "live", "case_id": None, "model": MODEL, "fields": verify(transcript, fields)}
