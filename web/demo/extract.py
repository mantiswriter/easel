"""Step 1: appointment transcript -> survey v3 intake fields, each with the exact words that support it.

This is the ONLY place the demo uses an LLM. Its output is a draft for the navigator to confirm field by field;
eligibility is decided later by the deterministic rules engine, never by the model.

Two modes:
  live    Claude (Anthropic API) reads the transcript. Needs the `anthropic` package and credentials
          (`ant auth login` or ANTHROPIC_API_KEY).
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
MODEL = os.environ.get("DEMO_MODEL", "claude-opus-5-5")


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


SAMPLES = load_samples()
BY_KEY = {_key(s["transcript"]): s for s in SAMPLES}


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
        props[f] = {"type": "object", "description": desc, "additionalProperties": False,
                    "required": ["value", "quote", "confirm"],
                    "properties": {"value": {"type": "string"}, "quote": {"type": "string"}, "confirm": {"type": "boolean"}}}
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


def live_extract(transcript: str, visit_date: str) -> dict:
    import anthropic  # imported here so saved mode needs no package

    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": _schema()}},
        messages=[{"role": "user", "content": f"Visit date: {visit_date}\n\nTranscript:\n<transcript>\n{transcript}\n</transcript>"}],
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("The model declined this transcript.")
    text = next(b.text for b in resp.content if b.type == "text")
    raw = json.loads(text)
    return {f: v for f, v in raw.items() if v.get("value") or v.get("quote")}


def extract(transcript: str, visit_date: str, mode: str = "auto") -> dict:
    transcript = transcript.replace("\r\n", "\n")
    saved = BY_KEY.get(_key(transcript))
    if mode == "saved" or (mode == "auto" and saved):
        if not saved:
            raise LookupError("No saved extraction for this transcript. Edited text needs live mode (Claude API).")
        return {"mode": "saved", "case_id": saved["id"], "model": None,
                "fields": verify(saved["transcript"], saved["fields"]), "not_in_survey": saved.get("not_in_survey")}
    fields = live_extract(transcript, visit_date)
    return {"mode": "live", "case_id": None, "model": MODEL, "fields": verify(transcript, fields)}
