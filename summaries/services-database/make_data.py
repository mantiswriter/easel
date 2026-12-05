"""Count the services database for the summary, the one sheet and their figures.

Usage (from the repo root, on main):
  python3 summaries/services-database/make_data.py
Reads data/services/out/services.json, data/services/evidence/characteristics.jsonl,
data/services/ratings/out/org_ratings.json and data/services/recommend.py (the recommender's need rules).
Writes headline, needs, counties, completeness, fit, sources and ratings JSON files ({rows, meta}) to data/.
"""
import collections as C
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
sys.path.insert(0, os.path.join(REPO, "data", "services"))
from lib.common import WA_COUNTIES  # noqa: E402
import recommend as R  # noqa: E402

SRC_TEXT = open(__file__).read()
CC = ("dcyf_child_care", "dcyf_eceap")
LABEL = {"childcare": "Child care", "pregnancy_and_parenting_support": "Pregnancy and parenting support",
         "health_coverage": "Health coverage help", "child_health": "Child health", "food": "Food",
         "baby_supplies": "Baby supplies", "safety": "Safety (DV, sexual assault)", "housing": "Housing",
         "money": "Money (cash help)", "emotional_support": "Emotional support", "transportation": "Transportation",
         "disability_support": "Disability support", "utilities": "Utilities", "time_off_work": "Time off work",
         "phone_internet": "Phone and internet", "social_connection": "Social connection",
         "caregiver_support": "Caregiver support", "pet_care": "Pet care", "employment": "Jobs",
         "education": "School and training", "financial_strain": "Money strain", "legal_help": "Legal help",
         "clothing_household": "Clothing and household", "home_repair_safety": "Home repair and safety",
         "medications": "Paying for prescriptions", "dental": "Dental care", "family_planning": "Family planning",
         "quit_tobacco": "Quitting tobacco", "immunizations": "Vaccines", "child_support": "Child support",
         "id_documents": "Getting an ID", "car_seat": "Car seat", "breast_pump": "Breast pump",
         "hygiene": "Hygiene (showers, laundry)", "diabetes": "Diabetes"}


def needs_of(s):
    tags = set(s["service_tags"])
    pr = {p["program_id"] for p in s["programs"]}
    m = {n for n in R.NEED_PROGRAMS if set(R.NEED_PROGRAMS[n]) & pr or R.NEED_TAGS.get(n, set()) & tags}
    lim = [R.TAG_NEEDS[t] for t in tags if t in R.TAG_NEEDS]
    if lim:
        m &= set().union(*lim)
    return m


def save(name, rows, desc):
    meta = [{"label": "make_data.py", "value": SRC_TEXT, "type": "code", "lang": "python"},
            {"label": "Input", "value": "data/services/out/services.json on main (build " + BUILT + ")"},
            {"label": "What", "value": desc}]
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump({"rows": rows, "meta": meta}, f, indent=0)


def has(v):
    return v not in (None, "", [], {})


d = json.load(open(os.path.join(REPO, "data/services/out/services.json")))
BUILT = json.load(open(os.path.join(REPO, "data/services/out/build_report.json")))["built_at"][:16].replace("T", " ") + " UTC"
os.makedirs(OUT, exist_ok=True)
serves = {c: [s for s in d if s["county"] == c or c in s["service_area"]] for c in WA_COUNTIES}
statewide = [s for s in d if set(WA_COUNTIES) <= set(s["service_area"]) or s.get("county") in (None, "", "Statewide")]
need_of = {s["id"]: needs_of(s) for s in d}

# needs
nm = C.Counter(n for s in d for n in need_of[s["id"]])
rows = []
for n in R.NEED_PROGRAMS:
    gap = [c for c in WA_COUNTIES if not any(n in need_of[s["id"]] for s in serves[c] if s not in statewide)]
    sw = sum(1 for s in statewide if n in need_of[s["id"]])
    gtxt = "none" if not gap else ("statewide lines only" if len(gap) == 39 else
                                   (", ".join(gap) if len(gap) <= 8 else f"{len(gap)} counties"))
    rows.append({"need": LABEL.get(n, n), "code": n, "services": nm.get(n, 0), "statewide": sw,
                 "gap_n": len(gap), "gap_counties": gtxt})
rows.sort(key=lambda r: -r["services"])
save("needs", rows, "Services meeting each client need (recommend.py rules); counties with no local service for it")

# counties
rows = []
for c in WA_COUNTIES:
    inc = serves[c]
    cc = sum(1 for s in inc if s["source_id"] in CC)
    rows.append({"county": c, "services": len(inc), "child_care_preschool": cc, "other": len(inc) - cc})
rows.sort(key=lambda r: -r["services"])
save("counties", rows, "Services sited in or serving each county (statewide lines included where their area lists it)")

# sources
src = C.Counter(s["source_id"] for s in d)
save("sources", [{"source": k, "name": next(s["source_name"] for s in d if s["source_id"] == k), "rows": v}
                 for k, v in src.most_common()], "Rows per source")

# completeness
nc = [s for s in d if s["source_id"] not in CC]


def fieldcount(rows_, f):
    if f == "hours":
        return sum(1 for s in rows_ if has(s.get("hours")) and s["source_id"] != "hrsa_health_centers")
    return sum(1 for s in rows_ if has(s.get(f)))


F = [("phone", "Phone"), ("address", "Street address"), ("url", "Website"), ("lat", "Map coordinates"),
     ("eligibility_notes", "Eligibility notes"), ("cost", "Cost (free or sliding)"),
     ("eligibility_requirements", "Eligibility rules, quoted"), ("accepts_apple_health", "Takes Apple Health"),
     ("hours", "Real opening hours"), ("languages", "Language listed"), ("access_mode", "Walk-in or appointment"),
     ("id_required", "ID rules"), ("transit_access", "Near transit")]
save("completeness", [{"field": lab, "rows_non_childcare": fieldcount(nc, f),
                       "pct_non_childcare": round(100 * fieldcount(nc, f) / len(nc)),
                       "rows_all": fieldcount(d, f), "pct_all": round(100 * fieldcount(d, f) / len(d))} for f, lab in F],
     "Rows with each field filled; hours exclude HRSA hours-per-week figures")

# fit
langs = C.Counter(l for s in d for l in s["languages"])
fit = C.Counter(t for s in d for t in s["fit_tags"])
fr = [{"group": "Fit", "label": "LGBTQ+ affirming", "rows": fit["lgbtq_affirming"]},
      {"group": "Fit", "label": "Culturally specific", "rows": sum(1 for s in d if s["culturally_specific_for"])},
      {"group": "Fit", "label": "Faith-based", "rows": fit["faith_based"]},
      {"group": "Fit", "label": "Disability-specific", "rows": sum(1 for s in d if has((s.get("attributes") or {}).get("disabilities_served")))}]
for l, n in langs.most_common():
    if l == "English" or l.startswith("Interpreters") or n < 16:
        continue
    fr.append({"group": "Language", "label": l, "rows": n})
save("fit", fr, "Rows listing each language (16 or more rows) and each identity or disability fit")

# ratings (separate official ratings table, PR 34)
rt = json.load(open(os.path.join(REPO, "data/services/ratings/out/org_ratings.json")))
rr = []
ea = C.Counter(r["value"] or "Enrolled, no level" for r in rt if r["rating_type"] == "early_achievers")
for lvl in ["5", "4", "3+", "3", "2", "Enrolled, no level"]:
    rr.append({"group": "Early Achievers (child care)", "label": "Level " + lvl if lvl[0].isdigit() else lvl, "rows": ea.get(lvl, 0)})
hb = C.Counter(r["value"] for r in rt if r["rating_type"] == "hrsa_quality_badges")
for lab, keys in [("3 or more badges", [k for k in hb if k and k >= 3]), ("1 or 2 badges", [1, 2]), ("No badge", [0])]:
    rr.append({"group": "HRSA quality badges (health centers)", "label": lab, "rows": sum(hb.get(k, 0) for k in keys)})
pe = [r["value"] for r in rt if r["rating_type"] == "hrsa_prenatal_early_entry"]
rr.append({"group": "First-trimester prenatal start (health centers)", "label": "80% or more", "rows": sum(1 for v in pe if v is not None and v >= 80)})
rr.append({"group": "First-trimester prenatal start (health centers)", "label": "Under 80%", "rows": sum(1 for v in pe if v is not None and v < 80)})
rr.append({"group": "First-trimester prenatal start (health centers)", "label": "Referral only", "rows": sum(1 for v in pe if v is None)})
save("ratings", rr, "Official quality ratings joined to services (data/services/ratings), by type and level")

# headline
ev = [json.loads(l) for l in open(os.path.join(REPO, "data/services/evidence/characteristics.jsonl"))]
cnt = {c: len(serves[c]) for c in WA_COUNTIES}
cc_n = sum(1 for s in d if s["source_id"] in CC)
edge = list(open(os.path.join(REPO, "evals/site_recs/edge_cases/intake.csv")))
head = {"total": len(d), "sources": len(src), "needs": len(R.NEED_PROGRAMS),
        "counties_covered": sum(1 for c in WA_COUNTIES if cnt[c]),
        "child_care_preschool": cc_n, "child_care_pct": round(100 * cc_n / len(d)), "non_childcare": len(nc),
        "quoted_claims": len(ev), "quotes_found": sum(1 for e in ev if (e.get("check") or {}).get("quote_found")),
        "rows_with_quote": sum(1 for s in d if s.get("evidence")),
        "with_language": sum(1 for s in d if s["languages"]), "real_hours": fieldcount(d, "hours"),
        "rated_services": len({r["service_id"] for r in rt}), "rating_rows": len(rt),
        "king": cnt["King"], "yakima": cnt["Yakima"], "smallest": min(cnt.values()),
        "smallest_county": min(cnt, key=cnt.get), "king_pct": round(100 * cnt["King"] / len(d)),
        "edge_profiles": len(edge) - 1, "no_need_rows": sum(1 for s in d if not need_of[s["id"]]), "built": BUILT}
save("headline", [head], "Headline counts")
print(json.dumps(head))
