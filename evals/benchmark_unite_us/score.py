"""Score the three top-3 lists per case with a fixed rubric, write scores.csv, results.json and scoring_sheet.md.

Rubric, 7 dimensions, each 0-2 (max 14):
  N  need match        rater judgment (judgments.py)
  E  eligibility       rater judgment (judgments.py)
  A  access            computed: distance vs the person's travel limit (same limits as the recommender: none 5 km,
                       public_transit 15, rideshare 20, car 40). In person: <= limit 2, <= 2x limit 1, else 0, unknown 1.
                       Phone/remote: 2, but 1 for Wi-Fi-only or no-voice-phone cases and 0 for the no-phone case.
                       In-person items for phone-only cases are capped at 1.
  L  language          computed: English speakers 2. Otherwise 2 if the listing names their language, 1 if the
                       listing names no languages, 0 if it names languages without theirs.
  C  contact details   computed: phone + hours + (address or remote) shown. 3 of 3 = 2, 2 of 3 = 1, else 0.
  X  eligibility shown computed: 2 = says whether THIS person qualifies, from program rules; 1 = states general
                       criteria ("open to anyone", or an eligibility text); 0 = nothing.
  S  source            computed: 2 = cites a public primary source we checked; 1 = curated directory listing with no
                       primary source shown; 0 = none.
X and S are features we built on purpose, so the headline is the core fit score N+E+A+L+C (max 10). Totals with
X and S are reported too.
"""
import csv, json, random, re, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from judgments import J

HERE = Path(__file__).resolve().parent
# Usage: score.py [ours_file suffix], e.g. score.py ours_top3_v2.json _v2 (default: the baseline, which also writes the sheet)
OURS_FILE, SUFFIX = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("ours_top3.json", "")
ITEMS = json.loads((HERE / f"items{SUFFIX}.json").read_text())
CASES = {c["case_id"]: c for c in json.loads((HERE / "extractions.json").read_text())}
OURS = {r["persona_id"].replace("SYN-", ""): r for r in json.loads((HERE / OURS_FILE).read_text())}
TOOLS = ("ours", "uniteus_raw", "uniteus_nav")
TRAVEL_KM = {"none": 5, "public_transit": 15, "rideshare": 20, "car": 40}
LANG_MATCH = {"Chinese": ("mandarin", "chinese"), "Russian": ("russian", "ukrainian"), "Other": ("dari", "persian", "farsi")}
REMOTE_LIMITED = {"AMB-07": 1, "AMB-22": 1, "AMB-24": 0}   # Wi-Fi only; no voice phone; no cell or internet
PHONE_ONLY = {"AMB-04"}
NEEDS_LANG = {"AMB-22": ("asl", "sign")}                  # English reader, but ASL for live contact


def f(cid, k):
    return (CASES[cid]["fields"].get(k) or {}).get("value") or ""


def our_label(it):
    for t in OURS[it["case_id"]]["top"][:3]:
        if t["name"] == it["name"]:
            return t["eligibility"], bool(t["programs"])
    return None, False


def score(it):
    cid = it["case_id"]
    n, e, needs, note = J[(cid, it["name"])]
    # access
    limit = TRAVEL_KM.get(f(cid, "transport"), 15)
    remote = it["remote"] or (it["tool"] == "ours" and it["distance_km"] is None and it["phone"] and not it["address"])
    if remote:
        a = REMOTE_LIMITED.get(cid, 2)
    elif it["distance_km"] is None:
        a = 1
    else:
        d = it["distance_km"]
        a = 2 if d <= limit else 1 if d <= 2 * limit else 0
        if cid in PHONE_ONLY:
            a = min(a, 1)
    # language
    lang = f(cid, "language")
    want = NEEDS_LANG.get(cid) or (None if lang == "English" else LANG_MATCH.get(lang, (lang.lower(),)))
    have = it["languages"].lower()
    l = 2 if not want else (2 if any(w in have for w in want) else 1 if not have.strip() else 0)
    # contact
    pts = it["phone"] + it["hours"] + (it["address"] or remote)
    c = 2 if pts == 3 else 1 if pts == 2 else 0
    # eligibility shown
    if it["tool"] == "ours":
        lab, progs = our_label(it)
        x = 2 if lab in ("eligible_now", "eligible_later", "likely_fit") and progs else 1 if lab else 0
    else:
        x = 1 if it["eligibility_text"].strip() else 0
    # source
    s = (2 if it["source_url"] or it["url"] else 1) if it["tool"] == "ours" else 1
    return dict(case_id=cid, tool=it["tool"], rank=it["rank"], name=it["name"], N=n, E=e, A=a, L=l, C=c, X=x, S=s,
                core=n + e + a + l + c, total=n + e + a + l + c + x + s, needs=needs, note=note)


GENERIC_ORGS = {"", "kingcounty", "publichealthseattlekingcounty"}


def orgk(s):
    return re.sub(r"[^a-z]", "", s.lower())


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).replace("the ", "").strip()


def main():
    rows = [score(it) for it in ITEMS]
    with open(HERE / f"scores{SUFFIX}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    by = defaultdict(list)
    for r in rows:
        by[(r["case_id"], r["tool"])].append(r)
    case_ids = sorted(CASES)
    asked = {cid: [x for x in f(cid, "help_wanted").split(";") if x] for cid in case_ids}

    per_case, agg = [], {}
    for cid in case_ids:
        pc = dict(case_id=cid, place=CASES[cid]["place"], needs_asked=asked[cid])
        for t in TOOLS:
            rs = by[(cid, t)]
            served = {n for r in rs for n in r["needs"].split(";") if n}
            pc[t] = dict(items=[r["name"] for r in rs], core_per_slot=round(sum(r["core"] for r in rs) / 3, 2),
                         total_per_slot=round(sum(r["total"] for r in rs) / 3, 2),
                         needs_covered=sorted(served & set(asked[cid])),
                         pct_needs=round(len(served & set(asked[cid])) / len(asked[cid]), 3))
        o = {norm(x) for x in pc["ours"]["items"]}
        pc["overlap_ours_raw"] = len(o & {norm(x) for x in pc["uniteus_raw"]["items"]})
        pc["overlap_ours_nav"] = len(o & {norm(x) for x in pc["uniteus_nav"]["items"]})
        oo = {orgk(i["org"]) for i in ITEMS if i["case_id"] == cid and i["tool"] == "ours"} - GENERIC_ORGS
        uo = {orgk(i["org"]) for i in ITEMS if i["case_id"] == cid and i["tool"] != "ours"} - GENERIC_ORGS
        pc["shared_orgs"] = sorted(x for x in oo if x and any(y and (x in y or y in x) for y in uo))
        per_case.append(pc)

    for t in TOOLS:
        rs = [r for r in rows if r["tool"] == t]
        k = len(rs)
        agg[t] = dict(
            items=k, empty_slots=3 * len(case_ids) - k,
            core_per_item=round(mean(r["core"] for r in rs), 2),
            core_per_slot=round(sum(r["core"] for r in rs) / (3 * len(case_ids)), 2),
            total_per_item=round(mean(r["total"] for r in rs), 2),
            total_no_source_per_item=round(mean(r["total"] - r["S"] for r in rs), 2),
            **{f"mean_{d}": round(mean(r[d] for r in rs), 2) for d in "NEALCXS"},
            pct_items_likely_eligible=round(sum(r["E"] == 2 for r in rs) / k, 3),
            pct_items_eligible_or_unclear=round(sum(r["E"] >= 1 for r in rs) / k, 3),
            pct_items_clearly_ineligible=round(sum(r["E"] == 0 for r in rs) / k, 3),
            pct_items_direct_need_match=round(sum(r["N"] == 2 for r in rs) / k, 3),
            pct_items_good_fit=round(sum(r["N"] == 2 and r["E"] == 2 for r in rs) / k, 3),
            pct_asked_needs_covered=round(
                sum(len(pc[t]["needs_covered"]) for pc in per_case) / sum(len(asked[c]) for c in case_ids), 3),
            cases_all_needs_covered=sum(pc[t]["pct_needs"] == 1 for pc in per_case),
        )
    for other in ("uniteus_raw", "uniteus_nav"):
        wl = [0, 0, 0]
        for pc in per_case:
            dlt = pc["ours"]["core_per_slot"] - pc[other]["core_per_slot"]
            wl[0 if dlt > 0.3 else 2 if dlt < -0.3 else 1] += 1
        agg[f"ours_vs_{other}_core_per_slot"] = dict(ours_wins=wl[0], ties=wl[1], ours_loses=wl[2],
                                                    tie_band="within 0.3 points per slot")
    agg["overlap"] = dict(cases_with_any_shared_item_raw=sum(pc["overlap_ours_raw"] > 0 for pc in per_case),
                          cases_with_any_shared_item_nav=sum(pc["overlap_ours_nav"] > 0 for pc in per_case),
                          shared_items_raw=sum(pc["overlap_ours_raw"] for pc in per_case),
                          shared_items_nav=sum(pc["overlap_ours_nav"] for pc in per_case),
                          cases_with_shared_org_any_unite_us_list=sum(bool(pc["shared_orgs"]) for pc in per_case),
                          method="items: exact match on normalised listing name; orgs: substring match on "
                                 "normalised org name, ignoring King County / Public Health")
    (HERE / f"results{SUFFIX}.json").write_text(json.dumps(dict(aggregate=agg, per_case=per_case), indent=1) + "\n")
    if SUFFIX:
        print(json.dumps(agg, indent=1))
        return

    # label-shuffled sheet: tool names, our "why"/eligibility labels and source names left out
    rng = random.Random(20261205)
    lines = ["# Scoring sheet (labels shuffled, seed 20261205)", "",
             "SYNTHETIC cases. Lists A/B/C are ours, Unite Us as-is and Unite Us navigator-picked, in a shuffled "
             "order per case. The key is in scoring_key.json. Fields that reveal the tool are left out.", ""]
    key = {}
    for cid in case_ids:
        order = list(TOOLS); rng.shuffle(order)
        key[cid] = dict(zip("ABC", order))
        c = CASES[cid]
        lines += [f"## {cid}, {c['place']}", "",
                  f"Asked for: {f(cid, 'help_wanted')}. Language: {f(cid, 'language')}. Transport: {f(cid, 'transport')}. "
                  f"Access: {c['not_in_survey_v3'].get('modality', '')}.", ""]
        for lab, t in zip("ABC", order):
            lines.append(f"**List {lab}**")
            its = [it for it in ITEMS if it["case_id"] == cid and it["tool"] == t]
            for it in its:
                d = "phone/remote" if it["distance_km"] is None else f"{it['distance_km']} km"
                lines.append(f"- {it['name']} ({it['org']}); {d}; phone {'y' if it['phone'] else 'n'}, hours "
                             f"{'y' if it['hours'] else 'n'}; languages: {it['languages'] or 'not listed'}")
            lines += ["- (empty slot)"] * (3 - len(its)) + [""]
    (HERE / "scoring_sheet.md").write_text("\n".join(lines) + "\n")
    (HERE / "scoring_key.json").write_text(json.dumps(key, indent=1) + "\n")
    print(json.dumps(agg, indent=1))


if __name__ == "__main__":
    main()
