"""Access burden: how hard is it to actually use this site? Computed only from fields we have evidence for.

Each factor is 'yes' (easy), 'no' (a barrier) or 'unknown'. Unknown is never counted as easy.
burden_score = 100 * confirmed-easy factors / all factors, so a site we know little about scores low and
says why. Person-specific factors (distance, language match) are added by recommend.py.
"""
from __future__ import annotations

import re

BADGES = {
    "walk_in": "Walk-in, no appointment",
    "no_id": "No ID needed",
    "free_or_sliding": "Free or sliding fee",
    "near_transit": "Near transit",
    "evening_weekend": "Evening or weekend hours",
    "no_waitlist": "No waitlist",
    "phone_option": "Can start by phone",
}
_ALWAYS = re.compile(r"24/7|24 hours a day|7 days a week", re.I)
_CLOSED = re.compile(r"closed[^;.]*", re.I)
_WEEKEND = re.compile(r"\b(sat|sun)(urday|day)?s?\b|weekend", re.I)
_PM = re.compile(r"\b(\d{1,2})(?::(\d\d))?\s*(?:pm|p\.m\.)", re.I)


def _evening(h: str) -> bool:
    """Open after 5 pm: any 'H(:MM) pm' later than 5:00 pm (so a '2-5 pm' slot is not evening)."""
    for hh, mm in _PM.findall(h):
        hh, mm = int(hh), int(mm or 0)
        if 5 <= hh <= 11 and (hh > 5 or mm > 0):
            return True
    return False


def factors(r: dict) -> dict:
    f = {}
    am = r.get("access_mode")
    f["walk_in"] = ("yes" if am in ("walk_in", "walk_in_or_appointment") else "no" if am in ("appointment", "referral_only")
                    else "unknown", "access_mode")
    idr = r.get("id_required")
    f["no_id"] = ("yes" if idr == "no" else "no" if idr == "yes" else "unknown", "id_required")
    cost = r.get("cost")
    f["free_or_sliding"] = ("yes" if cost in ("free", "sliding_scale") else "unknown", "cost")
    ta = r.get("transit_access")
    f["near_transit"] = ("yes" if ta == "yes" else "no" if ta == "no" else "unknown", "transit_access")
    h = r.get("hours") or ""
    open_text = _CLOSED.sub(" ", h)
    if _ALWAYS.search(h) or _WEEKEND.search(open_text) or _evening(open_text):
        f["evening_weekend"] = ("yes", "hours")
    else:
        f["evening_weekend"] = ("unknown", "hours" if h else "no hours listed")
    ws = r.get("waitlist_status")
    f["no_waitlist"] = ("yes" if ws == "open" else "no" if ws in ("waitlist", "closed") else "unknown", "waitlist_status")
    mod = r.get("modality") or []
    f["phone_option"] = ("yes" if set(mod) & {"phone", "virtual"} else "unknown", "modality")
    return f


def apply(r: dict) -> dict:
    f = factors(r)
    r["burden_inputs"] = {k: {"value": v, "based_on": b} for k, (v, b) in f.items()}
    easy = [k for k, (v, _) in f.items() if v == "yes"]
    r["access_badges"] = [BADGES[k] for k in easy]
    r["burden_score"] = round(100 * len(easy) / len(f))
    return r
