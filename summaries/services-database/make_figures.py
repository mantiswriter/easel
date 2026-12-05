"""Draw the summary figures from the JSON files in data/.

Usage (from the repo root): python3 summaries/services-database/make_figures.py
Needs matplotlib (pip install matplotlib). Writes PNGs to figures/.
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = os.path.join(HERE, "data"), os.path.join(HERE, "figures")
BLUE, ORANGE, GREY, INK, MUTED = "#2f6db5", "#e08a2c", "#c9ccd1", "#1f2328", "#5b6169"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#d0d4d9",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})

def rows(name):
    return json.load(open(os.path.join(DATA, name + ".json")))["rows"]

def hbar(labels, parts, colors, title, subtitle, fname, legend=None, pct=False, value_labels=None, height_per=0.32):
    n = len(labels)
    fig, ax = plt.subplots(figsize=(8, 1.3 + height_per * n), dpi=200)
    y = list(range(n))[::-1]
    left = [0] * n
    for part, color in zip(parts, colors):
        ax.barh(y, part, left=left, color=color, height=0.72)
        left = [a + b for a, b in zip(left, part)]
    mx = max(left) or 1
    for yi, total, vl in zip(y, left, value_labels or [None] * n):
        ax.text(total + mx * 0.01, yi, vl if vl is not None else (f"{total:.0f}%" if pct else f"{total:,}"),
                va="center", fontsize=9, color=INK)
    ax.set_yticks(y, labels, fontsize=9, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, (100 if pct else mx) * 1.12)
    ax.xaxis.set_visible(False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
    ax.set_title(subtitle, loc="left", fontsize=9.5, color=MUTED, pad=8)
    if legend:
        ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in colors], labels=legend,
                  loc="lower right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), bbox_inches="tight")
    plt.close(fig)

h = rows("headline")[0]
os.makedirs(OUT, exist_ok=True)

nd = rows("needs")
hbar([r["need"] for r in nd], [[r["services"] - r["statewide"] for r in nd], [r["statewide"] for r in nd]], [BLUE, ORANGE],
     f"Child care leads; {sum(r['gap_counties'] == 'statewide lines only' for r in nd)} of the {h['needs']} needs have only a statewide line",
     "Services that meet each client need, by the recommender's rules. A service can meet several needs.", "needs.png",
     legend=["Local services", "Statewide lines"], height_per=0.24)

ct = rows("counties")
hbar([r["county"] for r in ct], [[r["other"] for r in ct], [r["child_care_preschool"] for r in ct]], [BLUE, GREY],
     f"King has {h['king']:,} services; {h['smallest_county']} has {h['smallest']}",
     "Services sited in or serving each county (statewide lines not counted).", "counties.png",
     legend=["Other services", "Child care and preschool"], height_per=0.22)

cp = sorted(rows("completeness"), key=lambda r: -r["pct_non_childcare"])
hbar([r["field"] for r in cp], [[r["pct_non_childcare"] for r in cp]], [BLUE],
     "Phones are nearly complete; hours, languages and access rules are rare",
     f"Share of the {h['non_childcare']:,} services that are not child care or preschool.", "completeness.png", pct=True)

ft = rows("fit")
hbar([r["label"] for r in ft], [[r["rows"] for r in ft]], [BLUE],
     f"Only {h['with_language']} services list a language",
     "Services listing each language (16+ rows) or identity fit, from the source or the org's own words.", "fit.png")

NAMES = {"dcyf_child_care": "DCYF child care", "dcyf_eceap": "DCYF ECEAP preschool", "hrsa_health_centers": "HRSA health centers",
         "nppes_perinatal": "NPPES birth, midwife, doula", "headstart_locator": "Head Start", "doh_wic_clinics": "DOH WIC clinics",
         "curated": "Hand-curated", "hca_first_steps_mss": "HCA First Steps", "cms_rhc": "CMS rural clinics",
         "commerce_coordinated_entry": "Housing entry points", "samhsa_findtreatment": "SAMHSA treatment",
         "dshs_dv_programs": "DSHS DV programs", "dcyf_strengthening_families": "DCYF home visiting", "dshs_cso": "DSHS offices",
         "aoc_csap": "Sexual assault programs", "hca_nemt_brokers": "Ride brokers", "doh_cyshcn": "DOH CYSHCN",
         "commerce_liheap": "LIHEAP agencies", "wscap_caa": "Community action", "seattle_food_committee": "Seattle food banks",
         "wsda_efap_leads": "WSDA food leads", "statewide_lines": "Statewide lines"}
sr = rows("sources")
hbar([NAMES.get(r["source"], r["source"]) for r in sr], [[r["rows"] for r in sr]], [BLUE],
     f"{h['sources']} official sources; two DCYF child care files make up 46% of the rows",
     "Services contributed by each source.", "sources.png", height_per=0.24)
rt = rows("ratings")
hbar([f"{r['group'].split(' (')[0]}: {r['label']}" for r in rt], [[r["rows"] for r in rt]], [BLUE],
     f"{h['rated_services']:,} services carry an official quality rating",
     "DCYF Early Achievers levels for child care; HRSA quality badges and first-trimester prenatal start for health centers.",
     "ratings.png", height_per=0.3)
print("wrote", sorted(os.listdir(OUT)))
