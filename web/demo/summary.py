"""Note-style visit summary, built only from CONFIRMED form values. No LLM, no rewriting.

Each line is "<field label>: <answer label>" from fields.py, plus the exact transcript quote the answer came from
(kept only if it is a verbatim substring of the transcript). Key questions with no answer go under
"Not covered yet".
"""
from __future__ import annotations

from fields import FIELDS
import nudges as N

SECTIONS = [
    ("summary", "Summary", ["pregnancy_status", "due_date", "birth_date", "expected_babies", "first_pregnancy", "age",
                            "language", "breastfeeding", "risk_factors", "child_special_health_needs"]),
    ("asked", "What the client asked for", ["help_wanted", "priority_needs", "specific_help"]),
    ("home", "Home and household", ["adults_in_household", "children_ages", "housing_status", "hvs_worried_food",
                                    "hvs_food_ran_out", "transport", "zip", "county", "minor_lives_with_parents"]),
    ("work", "Work and money", ["employment", "household_income_monthly"]),
    ("coverage", "Coverage and current help", ["insurance", "current_benefits", "immigration_status", "community",
                                               "disability", "contact_preference", "safety", "lgbtq_affirming"]),
]
DECLINED = "Prefers not to say"


def answer_text(field: str, value: str) -> str:
    label, kind, opts = FIELDS[field]
    value = str(value)
    if value == "declined":
        return DECLINED
    names = dict(opts or [])
    if kind == "many":
        return ", ".join(DECLINED if v == "declined" else names.get(v, v.replace("_", " "))
                         for v in value.split(";") if v)
    if field == "household_income_monthly" and value.isdigit():
        return f"${int(value):,} a month"
    if kind == "rank":  # the client's order, most important first, named like the help_wanted choices
        hw = dict(FIELDS["help_wanted"][2])
        return ", ".join(f"{i}. {hw.get(v, v.replace('_', ' '))}" for i, v in enumerate([x for x in value.split(";") if x], 1))
    if kind == "ages":
        return ", ".join(value.split(";"))
    return names.get(value, value.replace("_", " "))


def build(fields: dict, transcript: str) -> dict:
    """fields: {field: {"value", "quote", "ok"}}. Only ok (confirmed) non-empty values are used."""
    confirmed = {f: v for f, v in fields.items() if f in FIELDS and v.get("ok") and not N.is_empty(v.get("value"))}
    sections, quoted = [], 0
    for sid, title, fs in SECTIONS:
        lines = []
        for f in fs:
            if f not in confirmed:
                continue
            q = confirmed[f].get("quote") or None
            if q is not None and q not in transcript:
                q = None
            quoted += q is not None
            lines.append({"field": f, "text": f"{FIELDS[f][0]}: {answer_text(f, confirmed[f]['value'])}", "quote": q})
        sections.append({"id": sid, "title": title, "lines": lines})

    values = {f: v.get("value") for f, v in fields.items()}
    missing = []
    for k in N.KEY_QUESTIONS:
        empty = [f for f in k["fields"] if N.is_empty(values.get(f))]
        if empty:
            missing.append({"field": empty[0], "key": k["key"], "text": k["title"] + (
                f" ({', '.join(N.PART[f] for f in empty)})" if len(k["fields"]) > 1 else ""), "quote": None})
    sections.append({"id": "not_covered", "title": "Not covered yet", "lines": missing, "faded": True})

    to_confirm = sum(1 for f, v in fields.items() if f in FIELDS and not N.is_empty(v.get("value")) and not v.get("ok"))
    footer = {"key_covered": N.covered(values), "key_total": len(N.KEY_QUESTIONS),
              "quoted": quoted, "to_confirm": to_confirm}
    return {"sections": sections, "footer": footer, "text": plain_text(sections, footer)}


def plain_text(sections, footer) -> str:
    out = ["Visit summary (synthetic demo)", ""]
    for s in sections:
        out.append(s["title"] + ":")
        out += [f"- {ln['text']}" for ln in s["lines"]] or ["- Nothing confirmed yet"]
        out.append("")
    out.append(f"Key questions covered: {footer['key_covered']} of {footer['key_total']} · "
               f"Answers with exact quotes: {footer['quoted']} · Answers to confirm: {footer['to_confirm']}")
    return "\n".join(out)
