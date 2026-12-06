"""Audit overrides (round 24): remove closed sites and merge true duplicates, from curated/audit_overrides.csv.

    id,action,into,reason,checked_on
    nppes_perinatal:123,remove,,"Practice closed: its own site says ...",2026-12-06
    nppes_perinatal:456,merge,nppes_perinatal:789,"Same practice listed twice in NPPES",2026-12-06

remove: the row is dropped (the reason is also logged in sources REJECTED).
blank_address: the street address (and coordinates) is cleared, city and ZIP kept: for a registry row whose address
        looks like a private home (an apartment or unit with no suite), so we never publish where a person lives.
set_address: the street address is replaced by `into`, as the organization's own page gives it (coordinates kept);
        `street | city | zip` also changes the town and clears the coordinates, which no longer apply.
set_phone: the phone is replaced by `into`, as the organization's own page gives it.
set_org: the organization name is replaced by `into` (round 30): for a list row whose provider is a person's name
        (a licensee), the program or center is named instead, so no row names a private individual.
set_url: the row's link becomes `into`, the organization's own page for that site where the address and phone (or
        org email) were confirmed (round 25); attributes.own_page_checked records the date.
clear_url: the row's link is removed (round 32): for a link whose domain now redirects to an unrelated site, so we
        never send a family there. attributes.url_cleared records the reason.
merge:  the row is dropped and its tags, programs, languages, modality and evidence are added to the `into` row,
        whose attributes list the merged ids. Only for the same service at the same site; distinct services at one
        site stay separate rows (the recommender already shows one place once).
"""
from __future__ import annotations

import csv
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "curated" / "audit_overrides.csv"
LISTS = ("service_tags", "languages", "modality", "fit_tags", "culturally_specific_for", "populations_served", "service_area")


def load(path: Path = PATH) -> list[dict]:
    if not path.exists():
        return []
    return list(csv.DictReader(path.open(encoding="utf-8")))


def apply(records: list[dict], rows: list[dict] | None = None) -> dict:
    """Apply overrides in place (records is mutated). Returns {removed, merged, missing}."""
    rows = load() if rows is None else rows
    by_id = {r["id"]: r for r in records}
    rep = {"removed": [], "merged": [], "missing": []}
    drop = set()
    for o in rows:
        rid, act = o["id"].strip(), o["action"].strip()
        rec = by_id.get(rid)
        if rec is None:
            rep["missing"].append(rid)
            continue
        if act == "remove":
            drop.add(rid)
            rep["removed"].append({"id": rid, "name": rec["name"], "reason": o["reason"]})
        elif act == "blank_address":
            rec["attributes"]["address_withheld"] = o["reason"]
            rec["address"], rec["lat"], rec["lon"] = None, None, None
            rep.setdefault("address_withheld", []).append(rid)
        elif act == "set_address":
            parts = [x.strip() for x in o["into"].split("|")]
            rec["address"] = parts[0]
            if len(parts) == 3:  # "street | city | zip": a move to another town; the old coordinates no longer apply
                rec["city"], rec["zip"] = parts[1], parts[2]
                rec["lat"], rec["lon"] = None, None
            rep.setdefault("address_fixed", []).append(rid)
        elif act == "set_phone":
            rec["phone"] = o["into"].strip()
            rep.setdefault("phone_fixed", []).append(rid)
        elif act == "set_org":
            rec["org"] = o["into"].strip()
            rep.setdefault("org_renamed", []).append(rid)
        elif act == "set_url":
            # Round 25: the organization's own page for this site, where its address and phone (or org email) were
            # confirmed. source_url (the list the row came from) is kept.
            rec["url"] = o["into"].strip()
            rec["attributes"]["own_page_checked"] = o.get("checked_on") or None
            rep.setdefault("url_set", []).append(rid)
        elif act == "clear_url":
            rec["url"] = None
            rec["attributes"]["url_cleared"] = o["reason"]
            rep.setdefault("url_cleared", []).append(rid)
        elif act == "merge":
            tgt = by_id.get(o["into"].strip())
            if tgt is None or tgt is rec:
                rep["missing"].append(o["into"])
                continue
            for f in LISTS:
                for v in rec.get(f) or []:
                    if v not in tgt[f]:
                        tgt[f].append(v)
            have = {(p["program_id"], p["relation"]) for p in tgt["programs"]}
            tgt["programs"] += [p for p in rec["programs"] if (p["program_id"], p["relation"]) not in have]
            for f, evs in (rec.get("evidence") or {}).items():
                tgt["evidence"].setdefault(f, []).extend(evs)
            for f in ("phone", "url", "hours", "email", "eligibility_notes"):
                tgt[f] = tgt.get(f) or rec.get(f)
            tgt["attributes"].setdefault("merged_ids", []).append(rid)
            drop.add(rid)
            rep["merged"].append({"id": rid, "into": tgt["id"], "reason": o["reason"]})
        else:
            raise ValueError(f"audit_overrides.csv: unknown action {act!r} for {rid}")
    records[:] = [r for r in records if r["id"] not in drop]
    return rep
