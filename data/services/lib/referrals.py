"""Referral follow-up log: which site a person was sent to, what happened, and navigator feedback.

This is where `community_feedback` comes from: short notes our own navigators write after following up,
which we are allowed to keep (unlike Google/Yelp/Reddit reviews). The repo holds SYNTHETIC rows only;
a real deployment keeps referrals in its own protected store, never in git.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

FIELDS = ["referral_id", "person_id", "service_id", "program_id", "date_sent", "status", "next_check_date",
          "outcome_note", "feedback_note", "feedback_by", "feedback_date"]
STATUSES = {"sent", "contacted", "waitlisted", "enrolled", "dropped"}
SQL = """
CREATE TABLE referrals (referral_id TEXT PRIMARY KEY, person_id TEXT NOT NULL, service_id TEXT, program_id TEXT,
    date_sent TEXT, status TEXT CHECK (status IN ('sent','contacted','waitlisted','enrolled','dropped')),
    next_check_date TEXT, outcome_note TEXT, feedback_note TEXT, feedback_by TEXT, feedback_date TEXT);
CREATE INDEX ix_referrals_service ON referrals(service_id);
-- Outcomes and navigator notes per site, for ranking and for the community_feedback column.
CREATE VIEW service_referral_stats AS
    SELECT service_id, COUNT(*) AS referrals,
           SUM(status = 'enrolled') AS enrolled, SUM(status = 'waitlisted') AS waitlisted,
           SUM(status = 'dropped') AS dropped, MAX(feedback_date) AS last_feedback
    FROM referrals GROUP BY service_id;
"""


def load(path: Path) -> tuple[list[dict], list[str]]:
    """Return (rows, problems). Rows with a non-synthetic person_id or a bad status are dropped."""
    if not path or not Path(path).exists():
        return [], []
    rows, problems = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            r = {k: (r.get(k) or "").strip() or None for k in FIELDS}
            if not (r["person_id"] or "").startswith("SYN"):
                problems.append(f"line {i}: person_id must be synthetic (SYN...); real referrals never go in git")
                continue
            if r["status"] not in STATUSES:
                problems.append(f"line {i}: status {r['status']!r} not in {sorted(STATUSES)}")
                continue
            for d in ("date_sent", "next_check_date", "feedback_date"):
                if r[d]:
                    try:
                        dt.date.fromisoformat(r[d])
                    except ValueError:
                        problems.append(f"line {i}: {d} is not an ISO date")
            rows.append(r)
    return rows, problems


def feedback_by_service(rows: list[dict], keep: int = 3) -> dict[str, str]:
    """Latest navigator notes per site, e.g. '2026-12-01 navigator: long line, friendly staff'."""
    notes: dict[str, list] = {}
    for r in rows:
        if r["service_id"] and r["feedback_note"]:
            notes.setdefault(r["service_id"], []).append((r["feedback_date"] or r["date_sent"] or "", r["feedback_by"] or "navigator", r["feedback_note"]))
    return {sid: " | ".join(f"{d} {who}: {note}".strip() for d, who, note in sorted(v, reverse=True)[:keep])
            for sid, v in notes.items()}


def write_csv(path: Path, rows: list[dict]):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows({k: r.get(k) for k in FIELDS} for r in rows)
