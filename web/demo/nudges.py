"""Key-question nudges for the confirm step: which of 5 key questions the visit didn't cover.

Deterministic, no LLM. A nudge shows only when a key field is EMPTY; "declined" (prefers not to say) is an
answer and never triggers one. Each nudge carries:
  quote     one whole sentence copied from the transcript (exact substring) found by a fixed keyword list,
            or None ("Not mentioned in the visit"). Never paraphrased.
  programs  how many programs the rules engine says this answer decides, read from the /api/plan result
            (each program's `missing` list, mapped to intake fields with the engine's FIELD_MAP). Never hard-coded.
"""
from __future__ import annotations

import re

import pipeline as P

E = P.E  # the run 3 rules engine, for FIELD_MAP

# Order matters: this is the order the card shows them in.
KEY_QUESTIONS = [
    {"key": "priorities", "title": "Client's priorities", "fields": ["help_wanted"], "section": "asked",
     "question": "What would help you most right now?",
     "why": "The client's answer picks the top 3 next steps and places.",
     "words": ["help with", "help me", "would like", "want", "need", "looking for", "worried about"]},
    {"key": "current_help", "title": "Help the client gets now", "fields": ["current_benefits"], "section": "coverage",
     "question": "Do you get Apple Health, Basic Food (EBT), WIC or cash help now?",
     "why": "So we don't send the client to apply for help they already have.",
     "words": ["WIC", "EBT", "food stamps", "Basic Food", "Apple Health", "Medicaid", "SNAP", "TANF", "SSI",
               "Section 8", "benefits", "assistance"]},
    {"key": "job", "title": "Work or school", "fields": ["employment"], "section": "work",
     "question": "Do you work or go to school now?",
     "why": "Work and school change which programs fit.",
     "words": ["work", "working", "job", "school", "laid off", "hours", "shift", "boss"]},
    {"key": "income", "title": "Household income", "fields": ["household_income_monthly"], "section": "work",
     "question": "About how much money does your home get each month, before tax?",
     "why": "Most programs have an income limit.",
     "words": ["a month", "per month", "an hour", "paycheck", "income", "money", "makes", "earn", "paid", "$"]},
]
KEY_FIELDS = [f for k in KEY_QUESTIONS for f in k["fields"]]
_SPEAKER = re.compile(r"^[A-Z][A-Za-z]{0,11}:\s*")
_SENT = re.compile(r"[^.!?\n]+[.!?]*")


def is_empty(v) -> bool:
    return v is None or str(v).strip() == ""


def sentences(transcript: str):
    """(speaker, sentence) for every sentence. Each sentence is an exact substring of the transcript."""
    out = []
    for line in transcript.replace("\r\n", "\n").split("\n"):
        m = _SPEAKER.match(line)
        who = m.group(0).split(":")[0] if m else ""
        body = line[m.end():] if m else line
        for s in _SENT.findall(body):
            s = s.strip()
            if len(s) > 3:
                out.append((who, s))
    return out


def _hit(sentence: str, words) -> bool:
    for w in words:
        if not w[0].isalnum():
            if w in sentence:
                return True
        elif re.search(r"(?<![A-Za-z])" + re.escape(w) + r"(?![A-Za-z])", sentence, re.I):
            return True
    return False


def find_quote(transcript: str, words):
    """First sentence that matches a keyword, client side first (clinician lines start 'C:'). None if no match."""
    sents = sentences(transcript)
    for want_client in (True, False):
        for who, s in sents:
            if (who != "C") == want_client and _hit(s, words) and s in transcript:
                return s
    return None


def _words(k: dict, empty: list) -> list:
    """Keywords for the empty parts only (a group keeps one list per field)."""
    w = k["words"]
    return [x for f in empty for x in w.get(f, [])] if isinstance(w, dict) else w


def _pick(q, empty: list) -> str:
    """A group asks only about its empty parts."""
    return " ".join(q[f] for f in empty) if isinstance(q, dict) else q


def gaps(fields: dict, transcript: str, plan: dict) -> list:
    """The key questions the visit didn't cover, in card order. `fields` maps field -> value."""
    out = []
    for k in KEY_QUESTIONS:
        empty = [f for f in k["fields"] if is_empty(fields.get(f))]
        if not empty:
            continue
        # programs waiting on any of the empty fields (count each program once)
        progs = sum(1 for p in plan.get("programs", [])
                    if any(f in empty for m in p.get("missing", []) for f in E.FIELD_MAP.get(m, [m])))
        out.append({"key": k["key"], "title": k["title"], "fields": empty, "section": k["section"],
                    "question": _pick(k["question"], empty), "why": k["why"],
                    "programs": progs, "quote": find_quote(transcript, _words(k, empty))})
    return out


def covered(fields: dict) -> int:
    return sum(1 for k in KEY_QUESTIONS if not any(is_empty(fields.get(f)) for f in k["fields"]))


def saved_questions(ask_later: list, fields: dict, ranked: list) -> list:
    """Questions the navigator saved for follow-up go first, then the ranked ones not already covered."""
    by_key = {k["key"]: k for k in KEY_QUESTIONS}
    out, seen = [], set()
    for key in ask_later:
        if key not in by_key:
            continue
        q = by_key[key]
        empty = [f for f in q["fields"] if is_empty(fields.get(f))] or q["fields"]
        out.append({"fields": empty, "plain": q["title"], "question": _pick(q["question"], empty), "programs": [], "saved": True})
        seen.update(empty)
    return out + [q for q in ranked if not seen.intersection(q["fields"])]
