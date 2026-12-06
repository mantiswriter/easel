#!/usr/bin/env python3
"""Write CASES.md: the 100 synthetic edge-case profiles, one section each.

    python3 evals/site_recs/edge_cases/cases_md.py      (run run.py first; reads intake.csv and recs.json)

Each section has the case's purpose, a plain description built from its intake fields, a sample intake quote,
what run.py checks, and our current top 3 with the result. The quote is SYNTHETIC: it is written by this script
from the profile's own fields (nothing else is added), to show how the person might put it at intake. No real
person said it. Deterministic, no network.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from personas_src import P  # noqa: E402

NEED = {"food": "food", "baby_supplies": "diapers and baby things", "emotional_support": "someone to talk to",
        "health_coverage": "health insurance", "pregnancy_and_parenting_support": "help with the pregnancy and parenting",
        "housing": "a place to live", "childcare": "child care", "transportation": "rides to appointments",
        "time_off_work": "time off work when the baby comes", "utilities": "help with the power and heating bills",
        "child_health": "care for my child's health needs", "phone_internet": "a working phone or internet",
        "money": "help with money", "safety": "to be safe at home", "disability_support": "help with my disability",
        "social_connection": "to meet other parents, I feel alone", "caregiver_support": "help as a caregiver",
        "pet_care": "help with my pet", "employment": "help finding work", "education": "to finish school or a GED",
        "financial_strain": "help with money stress and budgeting", "legal_help": "legal help with my housing",
        "home_repair_safety": "help fixing problems in my home", "rides": "rides for work and errands"}
NEED_PLAIN = {"food": "food", "baby_supplies": "baby supplies", "emotional_support": "emotional support",
              "health_coverage": "health coverage", "pregnancy_and_parenting_support": "pregnancy and parenting support",
              "housing": "housing", "childcare": "child care", "transportation": "transportation",
              "time_off_work": "time off work", "utilities": "utility bills", "child_health": "child health",
              "phone_internet": "phone or internet", "money": "money", "safety": "safety"}
PREG = {"pregnant": "pregnant", "postpartum": "postpartum", "pregnancy_ended_no_birth": "pregnancy ended without a birth",
        "not_pregnant": "not pregnant", "not_sure": "not sure if pregnant"}
HOUSING = {"stable": "stable housing", "at_risk": "at risk of losing housing", "no_steady_place": "no steady place to stay",
           "shelter": "staying in a shelter", "doubled_up": "doubled up with others", "hotel_motel": "staying in a motel",
           "declined": "housing not answered"}
TRANSPORT = {"car": "has a car", "none": "no car or transit", "public_transit": "uses public transit",
             "rideshare": "uses rideshare"}
INSURANCE = {"medicaid": "Apple Health (Medicaid)", "none": "no insurance", "private": "private insurance",
             "other": "other insurance", "not_sure": "not sure of insurance", "declined": "insurance not answered"}
WORK = {"full_time": "works full time", "part_time": "works part time", "not_working": "not working",
        "student": "student", "self_employed": "self-employed", "multiple_jobs": "works several jobs",
        "declined": "work not answered"}
IMM = {"refugee_asylee": "refugee or asylee", "undocumented": "undocumented", "lpr_under_5yr": "green card under 5 years",
       "declined": "immigration status not answered", "other_lawfully_present": "other lawful status", "daca": "DACA"}
RISK = {"perinatal_mental_health": "perinatal depression or anxiety", "intimate_partner_violence": "partner violence",
        "substance_use": "substance use", "high_risk_pregnancy": "high-risk pregnancy", "diabetes": "diabetes"}


# Display names only: fictional, never sent to the engine or recommender. Non-English speakers get a name
# common among speakers of that language; nothing else about the person is inferred from it.
NAMES = {f"EDGE-{i:02d}": n for i, n in enumerate(['Hannah', 'Kayla', 'Brooke', 'Tessa', 'Megan', 'Willa', 'Guadalupe', 'Erin', 'Destiny', 'Molly', 'Jasmine', 'Ashley', 'Lily', 'Danielle', 'Rachel', 'Lauren', 'Marisol', 'Kendra', 'Jordan', 'Farzana', 'Crystal', 'Shayla', 'Amber', 'Nicole', 'Ruth', 'Rosa', 'Heather', 'Sierra', 'Monique', 'Kelsey', 'Yesenia', 'Taylor', 'Caitlin', 'Hazel', 'Abby', 'Cassidy', 'Paige', 'Shawna', 'Tiana', 'Aaliyah', 'Courtney', 'Kristen', 'Riley', 'Keisha', 'Linh', 'Mackenzie', 'Priya', 'Brianna', 'Alexis', 'Natalie', 'Hodan', 'Selam', 'Mercy', 'Alejandra', 'Meron', 'Mei', 'Susan', 'Ji-woo', 'Kiara', 'Emily', 'Fiona', 'Tamara', 'Juana', 'Dana', 'Rowan', 'Maricel', 'Vanessa', 'Chelsea', 'Anastasia', 'Sarah', 'Jessica', 'Oksana', 'Daniela', 'Amanda', 'Laura', 'Brittany', 'Grace', 'Samantha', 'Lisa', 'Svetlana', 'Haley', 'Miriam', 'Morgan', 'Noor', 'Kimberly', 'Olivia', 'Felicitas', 'Maribel', 'Harpreet', 'Jazmin', 'Sophie', 'Simran', 'Allison', 'Leticia', 'Gulalai', 'Kaylee', 'Melissa', 'Andrea', 'Diane', 'Carol', 'Tsion', 'Nia', 'Soo-ah', 'Imani', 'Paola', 'Avery', 'Iryna', 'Abigail', 'Bianca', 'Camila', 'Delia', 'Elena', 'Faith', 'Gabriela', 'Hope', 'Ingrid', 'Joy', 'Kara', 'Leah', 'Mara', 'Nadia', 'Opal', 'Petra', 'Quinn', 'Rosalind', 'Sadie', 'Talia', 'Uma', 'Vera', 'Wren', 'Ximena', 'Yara', 'Zoe', 'Adele', 'Beth', 'Celeste', 'Daphne', 'Esme', 'Freya', 'Gemma', 'Holly', 'Iris', 'June', 'Kendall', 'Luz', 'Maeve', 'Nora', 'Odette', 'Pilar', 'Raina', 'Selena', 'Thea', 'Ursula', 'Viola', 'Whitney', 'Yolanda', 'Zara', 'Alma', 'Bonnie', 'Clara', 'Dolores', 'Eliza', 'Flora', 'Greta', 'Hollis', 'Isla', 'Jada', 'Kenzie', 'Lorena', 'Marisa', 'Nell', 'Orla', 'Poppy', 'Rhea', 'Sasha', 'Tova', 'Una', 'Vivian', 'Wynn', 'Yvette', 'Zinnia', 'Aurora', 'Blair', 'Corinne', 'Dina', 'Edie', 'Fern', 'Gwen', 'Hattie', 'Ivy', 'Juno', 'Kit', 'Lena', 'Marlee', 'Noelle', 'Ofelia', 'Penny', 'Renata', 'Sunny', 'Tamsin', 'Valeria', 'Wanda', 'Xochitl', 'Yasmin', 'Zelda', 'Araceli', 'Bethany', 'Carmen', 'Darla', 'Evelyn', 'Francine', 'Glenda', 'Harriet', 'Inez', 'Jolene', 'Katrina', 'Lucia', 'Mabel', 'Nasra', 'Hiwot', 'Ayan', 'Senait', 'Thu', 'Krystal', 'Ji-yeon', 'Oksana', 'Losa', 'Tanisha', 'Rocio', 'Yadira', 'Marlene', 'Brenda', 'Lupita', 'Renee', 'Tamika', 'Ximena R', 'Coral', 'Bree', 'Lan', 'Deja', 'Sigrid', 'Hana', 'Marta', 'Ifrah', 'Joanne', 'Kalani', 'Beatriz', 'Corazon', 'Anneliese', 'Rania', 'Dalia', 'Prudence', 'Itzel', 'Saoirse', 'Annika', 'Lourdes', 'Mirela', 'Tatum', 'Zainab', 'Shanice', 'Kaycee', 'Rosario', 'Shayna', 'Lenore', 'Ilse', 'Kiana', 'Maritza', 'Nhung', 'Odalys', 'Thuy', 'Kirsten', 'Mallory', 'Shantel', 'Brynn', 'Cheyenne', 'Ileana', 'Rosalind', 'Tamsin', 'Odalys', 'Junie', 'Marisol', 'Delphine', 'Kasey', 'Noor', 'Annika', 'Tova', 'Wren', 'Leilani', 'Paloma', 'Marisol', 'Hazel', 'Selam', 'Dalia', 'Yesenia', 'Brooke', 'Itzel', 'Rosalinda', 'Mahlet', 'Graciela', 'Wynona', 'Kalani', 'Ruth', 'Tigist', 'Yolotl', 'Amara', 'Desta'], 1)}


def lst(v):
    return [x for x in (v or "").split(";") if x]


def kids(r):
    ages = lst(r["children_ages"])
    if not ages:
        return ""
    return f"{len(ages)} child{'ren' if len(ages) > 1 else ''} (age{'s' if len(ages) > 1 else ''} {', '.join(ages)})"


def describe(r):
    bits = [f"Age {r['age']}" if r["age"] else "Age not given", PREG.get(r["pregnancy_status"], r["pregnancy_status"])]
    if r["pregnancy_status"] == "pregnant" and r["due_date"]:
        bits[-1] += f", due {r['due_date']}"
    if r["pregnancy_status"] == "postpartum" and r["birth_date"]:
        bits[-1] += f", birth {r['birth_date']}"
    if r["expected_babies"] in ("2", "3"):
        bits.append({"2": "twins", "3": "triplets"}[r["expected_babies"]])
    if r["minor_lives_with_parents"]:
        bits.append("minor, " + ("lives with parents" if r["minor_lives_with_parents"] == "TRUE" else "does not live with parents"))
    if kids(r):
        bits.append(kids(r))
    bits.append(f"{r['county']} County (ZIP {r['zip']})")
    bits.append(f"speaks {r['language']}")
    bits.append(WORK.get(r["employment"], r["employment"]) + (f", {r['hours_per_week']} h/week" if r["hours_per_week"] else ""))
    inc = r["income_earned_monthly"]
    if inc:
        bits.append(f"earns ${inc}/month" + (f" plus ${r['income_other_monthly']} other" if r["income_other_monthly"] else ""))
    bits.append(INSURANCE.get(r["insurance"], r["insurance"]))
    if r["current_benefits"]:
        ben = [b for b in lst(r["current_benefits"]) if b != "medicaid"]
        if ben:
            bits.append("gets " + ", ".join(b.replace("_", " ") for b in ben))
    bits.append(HOUSING.get(r["housing_status"], r["housing_status"]))
    bits.append(TRANSPORT.get(r["transport"], r["transport"]))
    if r["immigration_status"] in IMM:
        bits.append(IMM[r["immigration_status"]])
    for k in lst(r["risk_factors"]):
        bits.append(RISK.get(k, k))
    if r["child_special_health_needs"] == "yes":
        bits.append("child with special health needs")
    for k, v in (("religion", "no_preference"), ("diet", "none"), ("safety", "no_preference"),
                 ("lgbtq_affirming", "no_preference")):
        if r[k] and r[k] != v:
            bits.append({"religion": "religion", "diet": "diet", "safety": "safety preference",
                         "lgbtq_affirming": "LGBTQIA+ affirming"}[k] + f": {r[k].replace('_', ' ')}")
    for k, lab in (("community", "community preference"), ("disability", "disability"),
                   ("contact_preference", "prefers contact by"), ("home_problems", "home problems")):
        if r.get(k) and r[k] != "declined":
            bits.append(f"{lab}: {r[k].replace(';', ', ').replace('_', ' ')}")
    if r["veteran"] == "yes":
        bits.append("veteran")
    if r["hvs_worried_food"] in ("often", "sometimes") or r["hvs_food_ran_out"] in ("often", "sometimes"):
        bits.append("food insecure")
    return "; ".join(bits) + "."


MONTHS = "January February March April May June July August September October November December".split()


def month(d):
    return MONTHS[int(d[5:7]) - 1] if len(d) >= 7 else d


def gap(g):
    kind, _, val = g.partition(":")
    return {"direct": "met directly", "cover": "met", "speaks": "language", "any_tag": "tag",
            "any_fit": "marked"}.get(kind, kind) + ": " + NEED_PLAIN.get(val, val.replace("_", " "))


def quote(r):
    s = r["pregnancy_status"]
    first = {"pregnant": "I'm pregnant" + (f", due in {month(r['due_date'])}" if r["due_date"] else ""),
             "postpartum": "I had my baby" + (f" in {month(r['birth_date'])}" if r["birth_date"] else ""),
             "pregnancy_ended_no_birth": "I lost the pregnancy",
             "not_pregnant": "I'm not pregnant right now",
             "not_sure": "I think I might be pregnant, I'm not sure"}.get(s, "")
    parts = [first] if first else []
    if r["expected_babies"] in ("2", "3"):
        parts.append({"2": "it's twins", "3": "it's triplets"}[r["expected_babies"]])
    home = {"at_risk": "I might lose our place soon", "no_steady_place": "I don't have a steady place to stay",
            "shelter": "I'm staying at a shelter", "doubled_up": "we're staying with family",
            "hotel_motel": "we're in a motel"}.get(r["housing_status"])
    if home:
        parts.append(home)
    if r["transport"] == "none":
        parts.append("I don't have a car")
    needs = lst(r["help_wanted"])
    if needs:
        want = [NEED.get(n, NEED_PLAIN.get(n, n.replace('_', ' '))) for n in needs]
        parts.append("I need " + (want[0] if len(want) == 1 else ", ".join(want[:-1]) + " and " + want[-1]))
    else:
        parts.append("I'm not sure what I need")
    q = ". ".join(p[0].upper() + p[1:] for p in parts) + "."
    if r["language"] != "English":
        q += f" (said in {r['language']})"
    return q


def checks(x):
    out = []
    lab = {"cover": "must meet", "direct": "must meet directly", "forbid_tags": "must not offer",
           "forbid_prog": "must not deliver", "any_tag": "one pick tagged", "any_fit": "one pick marked",
           "speaks": "one pick lists language", "community": "one pick run for the community",
           "community_site": "one pick run for their chosen community"}
    for k, v in x.items():
        if k == "known_gap":
            continue
        if not isinstance(v, (list, tuple)):
            out.append(lab.get(k, k.replace("_", " ")))
            continue
        out.append(f"{lab.get(k, k.replace('_', ' '))} {', '.join(NEED_PLAIN.get(i, i.replace('_', ' ')) for i in v)}")
    if x.get("known_gap"):
        out.append("known data gap: " + ", ".join(gap(g) for g in x["known_gap"]))
    return "; ".join(out) or "general rules only"


SERVICES = HERE.parents[2] / "data" / "services" / "out" / "services.json"
QUOTE_ORDER = ["eligibility_requirements", "populations_served", "service_tags", "cost", "access_mode",
               "languages", "culturally_specific_for", "id_required", "modality", "fit_tags", "hours",
               "waitlist_status"]


def one_line(t):
    return " ".join(str(t).split()).replace("|", "/")


def source_lines(svc):
    """Up to two verbatim quotes (each one was found word for word on the live page by evidence/check.py), or
    the source name and our note when no checked quote exists. Notes are labelled as summaries, never as quotes."""
    out, seen = [], set()
    ev = svc.get("evidence") or {}
    for f in QUOTE_ORDER:
        for e in ev.get(f, []):
            q = one_line(e.get("quote") or "")
            if q and q not in seen and len(out) < 2:
                seen.add(q)
                out.append(f'   - Source quote ({f.replace("_", " ")}): "{q}" ([page]({e["url"]}))')
    if not out:
        if svc.get("eligibility_notes"):
            out.append(f"   - Source note (our summary, not a quote): {one_line(svc['eligibility_notes'])}")
        out.append(f"   - Source: {one_line(svc.get('source_name') or 'unknown')}"
                   + (f" ([link]({svc['source_url']}))" if svc.get("source_url") else ""))
    elif svc.get("source_url"):
        out.append(f"   - Record source: [{one_line(svc.get('source_name') or 'link')}]({svc['source_url']})")
    return out


def source_cell(svc):
    """One CSV cell: checked verbatim quotes, or our labelled summary when none exists."""
    ev, qs = svc.get("evidence") or {}, []
    for f in QUOTE_ORDER:
        for e in ev.get(f, []):
            q = one_line(e.get("quote") or "")
            if q and q not in qs and len(qs) < 2:
                qs.append(q)
    if qs:
        return "QUOTE: " + " / ".join(f'"{q}"' for q in qs)
    return "SUMMARY (not a quote): " + one_line(svc["eligibility_notes"]) if svc.get("eligibility_notes") else ""


def source_url(svc):
    for f in QUOTE_ORDER:
        for e in (svc.get("evidence") or {}).get(f, []):
            return e["url"]
    return svc.get("source_url") or ""


def main():
    svcs = {s["id"]: s for s in json.loads(SERVICES.read_text())}
    rows = {r["persona_id"]: r for r in csv.DictReader((HERE / "intake.csv").open())}
    recs = {r["persona_id"]: r for r in json.loads((HERE / "recs.json").read_text())}
    md = ["# The edge-case profiles", "",
          "All the people are **SYNTHETIC** (fictional), and so are their names, which are for display only and never reach the engine. Generated by `cases_md.py` from `personas_src.py`, "
          "`intake.csv` and `recs.json` (run `run.py` first).", "",
          "Each case has:", "",
          "- **Case:** what the profile is built to test.",
          "- **Profile:** the intake answers in plain words.",
          "- **Sample quote:** a SYNTHETIC line in the person's voice, written by the script from the intake fields "
          "only. Nobody said it. Non-English speakers are marked with the language they would say it in.",
          "- **Checks:** what `run.py` requires of our top 3 (the general rules apply to every case too).",
          "- **Our top 3 today:** the sites recommended, the needs each meets and the distance, plus the check "
          "result.",
          "- **Source text under each pick:** a *Source quote* is copied word for word from the program's own page "
          "and was found there by `data/services/evidence/check.py`. Where no checked quote exists yet, the pick "
          "shows our *Source note* (a summary, not a quote) and the dataset it came from.", ""]
    table = []
    for c in P:
        pid = "SYN-" + c["id"]
        r, rec = rows[pid], recs[pid]
        ch = rec["checks"]
        status = "FAIL" if ch["fail"] else "known gap" if ch["known_gap"] else "pass, warning" if ch["warn"] else "pass"
        md += [f"## {c['id']}: {NAMES[c['id']]} ({r['county']} County)", "",
               f"**Case:** {c['why']}", "",
               f"**Profile:** {describe(r)}", "",
               f"**Needs asked:** {', '.join(NEED_PLAIN.get(n, n.replace('_', ' ')) for n in lst(r['help_wanted'])) or 'none'}"
               + (f". **Also screened:** {', '.join(NEED_PLAIN.get(n, n) for n in rec['needs_screened'])}"
                  if rec["needs_screened"] else ""), "",
               f"> {quote(r)}", "",
               f"**Checks:** {checks(c['expect'])}", "",
               f"**Our top 3 today ({status}):**", ""]
        for i, t in enumerate(rec["top"], 1):
            d = f", {t['distance_km']} km" if t["distance_km"] is not None else ""
            md.append(f"{i}. {t['name']} ({', '.join(NEED_PLAIN.get(n, n) for n in t['needs_met']) or 'no asked need'}{d})")
            md += source_lines(svcs.get(t["service_id"], {}))
        if not rec["top"]:
            md.append("No site recommended.")
        probs = ch["fail"] + ch["known_gap"] + ["warning: " + w for w in ch["warn"]]
        if probs:
            md += ["", "Notes: " + "; ".join(probs)]
        md.append("")
        row = {"id": c["id"], "name": NAMES.get(c["id"], ""), "synthetic": "yes", "county": r["county"],
               "zip": r["zip"], "case": c["why"], "pregnancy_status": PREG.get(r["pregnancy_status"], r["pregnancy_status"]),
               "age": r["age"], "language": r["language"], "insurance": INSURANCE.get(r["insurance"], r["insurance"]),
               "housing": HOUSING.get(r["housing_status"], r["housing_status"]),
               "transport": TRANSPORT.get(r["transport"], r["transport"]), "profile": describe(r),
               "needs_asked": ", ".join(NEED_PLAIN.get(n, n.replace('_', ' ')) for n in lst(r["help_wanted"])),
               "needs_screened": ", ".join(NEED_PLAIN.get(n, n) for n in rec["needs_screened"]),
               "sample_quote_synthetic": quote(r), "checks": checks(c["expect"]), "result": status,
               "notes": "; ".join(probs)}
        for i in range(3):
            t = rec["top"][i] if i < len(rec["top"]) else None
            svc = svcs.get(t["service_id"], {}) if t else {}
            row.update({f"pick{i+1}": t["name"] if t else "",
                        f"pick{i+1}_needs_met": ", ".join(NEED_PLAIN.get(n, n) for n in t["needs_met"]) if t else "",
                        f"pick{i+1}_km": t["distance_km"] if t and t["distance_km"] is not None else "",
                        f"pick{i+1}_source_text": source_cell(svc) if t else "",
                        f"pick{i+1}_source_url": source_url(svc) if t else ""})
        table.append(row)
    (HERE / "CASES.md").write_text("\n".join(md))
    with (HERE / "CASES.csv").open("w", newline="", encoding="utf-8-sig") as f:  # BOM so Excel reads UTF-8
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    print(len(P), "cases written to CASES.md and CASES.csv")


if __name__ == "__main__":
    main()
