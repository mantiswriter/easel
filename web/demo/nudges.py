"""Key-question nudges for the confirm step: which of 5 key questions the visit didn't cover.

Deterministic, no LLM. A nudge shows only when a key field is EMPTY; "declined" (prefers not to say) is an
answer and never triggers one. Each nudge carries:
  quote     one whole sentence copied from the transcript (exact substring) found by a fixed keyword list,
            or None ("Not mentioned in the visit"). Never paraphrased.
  programs  how many programs the rules engine says this answer decides, read from the /api/plan result
            (each program's `missing` list, mapped to intake fields with the engine's FIELD_MAP). Never hard-coded.
"""
from __future__ import annotations

import datetime as dt
import re

import pipeline as P

E = P.E  # the run 3 rules engine, for FIELD_MAP

# Order matters: this is the order the card shows them in.
KEY_QUESTIONS = [
    {"key": "priorities", "title": "Her priorities", "fields": ["help_wanted"], "section": "asked",
     "question": "What would help you most right now?",
     "why": "Her answer picks the top 3 next steps and places.",
     "words": ["help with", "help me", "would like", "want", "need", "looking for", "worried about"]},
    {"key": "current_help", "title": "Help she gets now", "fields": ["current_benefits"], "section": "coverage",
     "question": "Do you get Apple Health, Basic Food (EBT), WIC or cash help now?",
     "why": "So we don't send her to apply for help she already has.",
     "words": ["WIC", "EBT", "food stamps", "Basic Food", "Apple Health", "Medicaid", "SNAP", "TANF", "SSI",
               "Section 8", "benefits", "assistance"]},
    {"key": "social_needs", "title": "Home, food and rides",
     "fields": ["housing_status", "hvs_worried_food", "hvs_food_ran_out", "transport"], "section": "home",
     "question": {"housing_status": "Where are you staying now?",
                  "hvs_worried_food": "In the last year, did you worry food would run out?",
                  "hvs_food_ran_out": "Did food run out before you had money to buy more?",
                  "transport": "How do you get to your visits?"},
     "why": "Shows needs she may not ask for, like food, a safe place to live, or rides.",
     "words": {"housing_status": ["rent", "landlord", "apartment", "lives with", "live with", "staying", "shelter",
                                  "evict", "couch", "mortgage"],
               "hvs_worried_food": ["food", "groceries", "hungry", "eat", "meals"],
               "hvs_food_ran_out": ["food", "groceries", "hungry", "eat", "meals"],
               "transport": ["bus", "car", "ride", "rides", "drive", "transit", "train"]}},
    {"key": "job", "title": "Work or school", "fields": ["employment"], "section": "work",
     "question": "Do you work or go to school now?",
     "why": "Work and school change which programs fit.",
     "words": ["work", "working", "job", "school", "laid off", "hours", "shift", "boss"]},
    {"key": "income", "title": "Household income", "fields": ["household_income_monthly"], "section": "work",
     "question": "About how much money does your home get each month, before tax?",
     "why": "Most programs have an income limit.",
     "words": ["a month", "per month", "an hour", "paycheck", "income", "money", "makes", "earn", "paid", "$"]},
]
# Short names for the parts of a group, shown as "Not asked yet: ..."
PART = {"housing_status": "where she stays", "hvs_worried_food": "worry about food",
        "hvs_food_ran_out": "food running out", "transport": "rides"}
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
                    "parts": [PART[f] for f in empty if f in PART] if len(k["fields"]) > 1 else [],
                    "programs": progs, "quote": find_quote(transcript, _words(k, empty))})
    return out


def covered(fields: dict) -> int:
    return sum(1 for k in KEY_QUESTIONS if not any(is_empty(fields.get(f)) for f in k["fields"]))


def follow_up_tasks(plan: dict, ask_later: list, visit_date: str, fields: dict | None = None) -> list:
    """'Ask at follow-up' nudges become dated tasks on the first follow-up date the engine already set."""
    by_key = {k["key"]: k for k in KEY_QUESTIONS}
    dates = sorted(f["date"] for f in plan.get("follow_ups", []) if f.get("kind") == "program")
    day = dates[0] if dates else (dt.date.fromisoformat(visit_date) + dt.timedelta(days=7)).isoformat()
    out = []
    for k in ask_later:
        if k not in by_key:
            continue
        q = by_key[k]
        empty = [f for f in q["fields"] if fields is None or is_empty(fields.get(f))] or q["fields"]
        out.append({"date": day, "what": f"Ask: {_pick(q['question'], empty)}", "kind": "ask"})
    return out
