"""Build a printable PDF of the intake form from survey_v3.json.

    python3 summaries/intake-form/make_pdf.py

Writes intake-form.html and intake-form.pdf next to this script. The PDF step uses the Playwright + Chromium
that comes with the dev container (node); if node or Playwright is missing, the HTML is still written and can be
printed to PDF from any browser. Question wording, answers, "why we ask" and "when to ask" all come from the survey
JSON, so re-running after a survey change keeps the PDF current.
"""
from __future__ import annotations

import html
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SURVEY = ROOT / "evals" / "persona_experiment" / "v3" / "survey_v3.json"
sys.path.insert(0, str(ROOT / "data" / "services"))
from lib.taxonomy import COMMUNITIES, DISABILITIES  # noqa: E402

# Plain-language "when to ask", by question id (the JSON's ask_if uses field codes).
WHEN = {
    "due_date": "If pregnant now",
    "birth_date": "If they had a baby in the last year",
    "expected_babies": "If pregnant, and only when it could change a result",
    "financial_strain": "Skip if they already picked “Money for bills”",
    "hvs_worried_food": "Skip if they already picked “Food”",
    "hvs_food_ran_out": "Skip if they picked “Food”, or if the last answer was often or sometimes true",
    "rent_late_12mo": "If they have their own place, and didn’t pick “A safe place to live”",
    "home_problems": "Not asked if they are in a shelter or have no steady place",
    "current_benefits": "Only when it could change a result",
    "insurance": "Only when it could change a result",
    "child_special_health_needs": "If they have children or a baby",
    "breastfeeding": "If they had a baby in the last year, and only when it could change a result",
    "first_pregnancy": "Only when it could change a result",
    "risk_factors": "Only when it could change a result",
    "age": "Only when it could change a result",
    "minor_lives_with_parents": "If under 18",
    "immigration_status": "Only when it could change a result. Always asked last",
    "followup_preference": "Unless they picked “Nothing right now”",
}
OPTIONAL = {"risk_factors", "immigration_status", "fit_prefs", "lgbtq_affirming", "community", "disability",
            "contact_preference"}
USED_FOR = {
    "interpreter only; never eligibility": "Getting an interpreter only",
    "order of results only": "Order of results only, never eligibility",
    "ranking only": "Order of results only, never eligibility",
    "follow-up only; never eligibility or order": "Follow-up only",
    "flags only": "Flags rules that differ for people under 18",
    "eligibility (flag)": "Eligibility (whose income counts)",
    "eligibility (CYSHCN referral) and order": "Eligibility (care coordination for children) and order",
    "eligibility (Basic Food, PWA, TANF only)": "Eligibility for Basic Food and cash help only",
}
LABEL = {"often": "Often true", "sometimes": "Sometimes true", "never": "Never true", "yes": "Yes", "no": "No",
         "not_sure": "Not sure", "declined": "Prefer not to answer", "skip": "Skip"}
SOFT = {"Prefer not to answer", "Not sure", "Skip", "None of the above", "Nothing right now", "No preference"}

# Field codes and stored values, for the appendix (docs/intake-fields.md is the contract).
HELP_CODES = ("food housing health_insurance bills child_care rides baby_supplies utilities phone_internet "
              "emotional_support time_off_work pregnancy_baby_support child_health_needs disability_support "
              "social_connection caregiver_support pet_care employment education financial_strain legal_help "
              "clothing_household home_repair_safety medications dental family_planning quit_tobacco immunizations "
              "child_support id_documents car_seat breast_pump none_right_now declined").split()
CODES = {
    "language": "language name as written (English, Spanish, ...)",
    "expected_babies": "one, twins_or_more, not_sure",
    "due_date": "date (YYYY-MM-DD), not_sure, declined",
    "birth_date": "date (YYYY-MM-DD), declined",
    "adults_in_household": "number, declined",
    "children_ages": "list of ages in years, none, not_sure, declined",
    "household_income_monthly": "dollars per month, not_sure, declined",
    "current_benefits": "apple_health, basic_food, wic, tanf, ssi, public_housing, none, declined",
    "insurance": "medicaid, private, other, none, not_sure, declined",
    "employment": "full_time, part_time, multiple_jobs, self_employed, in_school, not_working, declined",
    "first_pregnancy": "yes, no, declined",
    "risk_factors": "high_blood_pressure, diabetes, high_risk_pregnancy, depression_anxiety, substance_use, declined",
    "age": "number, declined",
    "immigration_status": "us_citizen, lpr_5yr_plus, lpr_under_5yr, refugee_asylee, other_lawfully_present, daca, "
                          "undocumented, declined",
    "fit_prefs": "religion, diet, safety (free text)",
    "community": ", ".join(COMMUNITIES) + ", declined",
    "disability": ", ".join(DISABILITIES) + ", none, declined",
    "contact_preference": "call, text_or_online, in_person",
    "zip_county": "zip, county (text)",
}

# Asked on the demo screen but not in the spoken survey.
LOCATION_Q = {"id": "zip_county", "field": "zip, county", "text": "ZIP code and county",
              "answers": "blank:ZIP code|blank:County",
              "why": "So we can show places near the client and county programs.",
              "affects": "Which places are shown, and county programs", "nav_fills": True}

e = html.escape


def options(q):
    a = q.get("answers")
    if isinstance(a, dict):
        return list(a.values())
    if isinstance(a, list):
        return [LABEL.get(x, x) for x in a]
    if a.startswith("pick any:"):
        return [LABEL.get(x.strip(), x.strip()) for x in a[len("pick any:"):].split("|")]
    if a.startswith("blank:"):
        return ["__" + x.split(":", 1)[1] for x in a.split("|")]
    if a == "free choice | skip":
        return ["__Write in", "Skip"]
    # "number | declined", "date | not_sure | declined", ...
    parts = [x.strip() for x in a.split("|")]
    blank = {"date": "Date", "number": "Number", "dollars": "$ per month", "list of ages": "Ages"}.get(parts[0], parts[0])
    return ["__" + blank] + [{"none": "None"}.get(p, LABEL.get(p, p)) for p in parts[1:]]


def render_q(n, q):
    opts = options(q)
    multi = q.get("type") == "multi" or str(q.get("answers", "")).startswith("pick any")
    box = "☐"
    items = []
    for o in opts:
        if o.startswith("__"):
            items.append(f'<div class="opt blank"><span class="lbl">{e(o[2:])}</span><span class="line"></span></div>')
        else:
            cls = "opt soft" if o in SOFT or o.startswith("Prefer not") else "opt"
            items.append(f'<div class="{cls}"><span class="box">{box}</span>{e(o)}</div>')
    longest = max((len(o) for o in opts), default=0)
    cols = 1 if longest > 62 else 2 if (longest > 26 or len(opts) <= 4) else 3
    if any(o.startswith("__") for o in opts):
        cols = 1
    tags = []
    qid = q["id"]
    if q.get("nav_fills"):
        tags.append('<span class="tag nav">Navigator fills in</span>')
    if qid in OPTIONAL:
        tags.append('<span class="tag opt-tag">Optional</span>')
    if q.get("ask_if") == "always":
        tags.append('<span class="tag always">Always asked</span>')
    elif qid in WHEN:
        tags.append(f'<span class="tag when">Ask: {e(WHEN[qid])}</span>')
    pick = '<span class="pick">Pick all that apply</span>' if multi else ""
    affects = q.get("affects", "")
    used = USED_FOR.get(affects, affects[:1].upper() + affects[1:])
    meta = []
    if q.get("why"):
        meta.append(f'<div class="why"><b>Why we ask:</b> {e(q["why"])}</div>')
    if used:
        meta.append(f'<div class="why"><b>Used for:</b> {e(used)}</div>')
    note = (q.get("note_for_navigator") or "").replace(" (none_right_now)", "")
    note_html = f'<div class="note"><b>Navigator note:</b> {e(note)}</div>' if note else ""
    return f"""<div class="q">
  <div class="qhead"><span class="num">{n}</span><div class="qtext">{e(q["text"])} {pick}</div></div>
  <div class="tags">{''.join(tags)}</div>
  <div class="opts c{cols}">{''.join(items)}</div>
  {''.join(meta)}{note_html}
</div>"""


def build():
    s = json.loads(SURVEY.read_text())
    out, rows, n = [], [], 0
    for sec in s["sections"]:
        qs = list(sec["questions"])
        if sec["id"] == "housing_transport":
            qs.insert(1, LOCATION_Q)
        block = [f'<h2>{e(sec["title"])}</h2>']
        if sec.get("intro"):
            intro = sec["intro"]
            if sec["id"] == "optional_fit":
                intro = "All optional. None of these change what the client qualifies for; they only move good fits up the list."
            block.append(f'<p class="intro">{e(intro)}</p>')
        group = None
        for q in qs:
            if q.get("group") and q["group"] != group:
                group = q["group"]
                block.append(f'<h3>{e(group)}</h3>')
            n += 1
            block.append(render_q(n, q))
            field = q.get("field") or ", ".join(q.get("fields", []))
            a = q.get("answers")
            if q["id"] == "help_wanted":
                codes = ", ".join(HELP_CODES)
            elif q["id"] in CODES:
                codes = CODES[q["id"]]
            elif isinstance(a, dict):
                codes = ", ".join(a)
            elif isinstance(a, list) and all(x == x.lower() for x in a):
                codes = ", ".join(a)
            else:
                codes = ""
            rows.append(f"<tr><td>{n}</td><td><code>{e(field)}</code></td><td>{e(codes)}</td></tr>")
        out.append(f'<section>{"".join(block)}</section>')
    return s, n, "".join(out), "".join(rows)


CSS = """
@page { size: Letter; margin: 0.6in 0.65in 0.7in; }
* { box-sizing: border-box; }
body { font-family: Inter, 'DejaVu Sans', sans-serif; color: #1d2433; font-size: 10.5pt; line-height: 1.38; margin: 0; }
h1 { font-size: 22pt; margin: 0 0 2px; letter-spacing: -0.3px; }
.sub { color: #5a6273; margin: 0 0 14px; font-size: 10.5pt; }
h2 { font-size: 13.5pt; margin: 18px 0 8px; padding: 5px 10px; background: #26456e; color: #fff; border-radius: 4px;
     break-after: avoid; }
h3 { font-size: 11pt; margin: 12px 0 6px; color: #26456e; border-bottom: 1px solid #c9d3e3; padding-bottom: 2px;
     break-after: avoid; }
.intro { color: #444c5c; font-style: italic; margin: 0 0 8px; }
.q { border: 1px solid #dde2ea; border-radius: 6px; padding: 7px 11px 7px; margin: 0 0 7px; break-inside: avoid; }
.qhead { display: flex; gap: 9px; align-items: baseline; }
.num { flex: none; min-width: 20px; height: 20px; border-radius: 10px; background: #e8eef7; color: #26456e;
       font-weight: 700; font-size: 9pt; text-align: center; line-height: 20px; }
.qtext { font-weight: 600; font-size: 11pt; }
.pick { font-weight: 400; font-style: italic; color: #5a6273; font-size: 9.5pt; white-space: nowrap; }
.tags { margin: 4px 0 5px 29px; }
.tag { display: inline-block; font-size: 8pt; padding: 1px 7px; border-radius: 9px; margin-right: 5px; font-weight: 600; }
.always { background: #e4f2e7; color: #23633a; }
.when { background: #fff3dc; color: #7a5200; }
.opt-tag { background: #ece6f7; color: #523a8a; }
.nav { background: #e3eef9; color: #1f4f80; }
.opts { margin: 0 0 4px 29px; display: grid; column-gap: 14px; row-gap: 1px; }
.opts.c1 { grid-template-columns: 1fr; } .opts.c2 { grid-template-columns: 1fr 1fr; }
.opts.c3 { grid-template-columns: 1fr 1fr 1fr; }
.opt { font-size: 10pt; padding-left: 18px; text-indent: -18px; }
.box { display: inline-block; width: 18px; text-indent: 0; font-size: 11pt; color: #26456e; }
.soft { color: #6b7280; font-style: italic; }
.blank { display: flex; align-items: flex-end; gap: 8px; margin: 3px 0 4px; }
.blank .lbl { font-size: 9.5pt; color: #5a6273; min-width: 70px; }
.blank .line { flex: none; width: 2.6in; border-bottom: 1px solid #8a93a3; height: 14px; }
.why { margin-left: 29px; font-size: 8.8pt; color: #5a6273; }
.why b { color: #444c5c; font-weight: 600; }
.note { margin: 5px 0 0 29px; font-size: 8.8pt; background: #f4f6f9; border-left: 3px solid #26456e; padding: 3px 8px; }
.box-panel { border: 1px solid #c9d3e3; background: #f7f9fc; border-radius: 6px; padding: 9px 13px; margin: 0 0 10px;
             font-size: 9.6pt; break-inside: avoid; }
.box-panel p { margin: 3px 0; } .box-panel ul { margin: 3px 0 0; padding-left: 18px; }
.say { font-style: italic; }
.legend span.tag { margin-right: 2px; }
table { border-collapse: collapse; width: 100%; font-size: 8.3pt; }
th, td { border: 1px solid #dde2ea; padding: 3px 6px; vertical-align: top; text-align: left; }
th { background: #eef2f8; }
tr { break-inside: avoid; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8pt; }
.appendix { break-before: page; }
.appendix h2 { margin-top: 0; }
.small { font-size: 9pt; color: #5a6273; }
"""


def main():
    s, total, body, rows = build()
    today = date.today().isoformat()
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Intake form</title><style>{CSS}</style></head><body>
<h1>Perinatal benefits navigator: intake form</h1>
<p class="sub">Washington State. What a navigator asks a pregnant or postpartum client. Survey v{e(str(s['version']))}, as of {today}. {total} questions.</p>
<div class="box-panel legend">
  <p><b>How to read this form.</b> Questions are in the order a navigator asks them, read aloud or filled in on a phone.
  The client can skip <b>any</b> question; most also offer <span class="soft">Prefer not to answer</span>.
  A skipped, “Not sure” or “Prefer not to answer” answer is treated as missing information, never as “no”.</p>
  <p><span class="tag always">Always asked</span> asked of everyone.
  <span class="tag when">Ask: …</span> asked only in that situation; many are asked only when the answer could change a result.
  <span class="tag opt-tag">Optional</span> the client chooses whether to answer.
  <span class="tag nav">Navigator fills in</span> not read aloud.</p>
  <p><b>Used for</b> says whether an answer decides eligibility or only changes the order of the results.
  Eligibility is decided by fixed rules, never by AI.</p>
</div>
<div class="box-panel">
  <p><b>Opening (read aloud):</b> <span class="say">“{e(s['opener']['text'])}”</span></p>
  <p class="small"><b>Navigator note:</b> {e(s['opener']['note_for_navigator'])}</p>
</div>
{body}
<div class="box-panel">
  <p><b>Closing (read aloud):</b> <span class="say">“{e(s['closing']['text'])}”</span></p>
</div>
<div class="appendix">
<h2>Appendix: field codes</h2>
<p class="small">For engineers and for matching against other forms. Each question number maps to the field name the tool
stores and the values it can take. The contract is <code>docs/intake-fields.md</code>; the question wording is
<code>evals/persona_experiment/v3/survey_v3.json</code>. Synthetic data only: no real client answers are stored.</p>
<table><tr><th>#</th><th>Field</th><th>Stored values</th></tr>{rows}</table>
<p class="small" style="margin-top:8px"><b>Not asked, worked out by the tool:</b> <code>household_size</code>
(adults + children + babies expected), weeks pregnant (from the due date), time since birth (from the birth date),
<code>state</code> (Washington).</p>
<p class="small"><b>Social needs screening items</b> are cited as required: Hunger Vital Sign (Hager et al., Pediatrics 2010),
adapted to first person; AHC HRSN financial strain and housing quality items, used as published under CMS’s citation terms.</p>
</div>
</body></html>"""
    page = HERE / "intake-form.html"
    page.write_text(doc)
    pdf = HERE / "intake-form.pdf"
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{page}'); await p.waitForTimeout(300);
  await p.pdf({{ path: '{pdf}', format: 'Letter', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;color:#888;width:100%;padding:0 0.65in;display:flex;justify-content:space-between;font-family:sans-serif"><span>Perinatal benefits navigator · intake form · {today}</span><span>Page <span class=pageNumber></span> of <span class=totalPages></span></span></div>' }});
  await b.close();
}})();"""
    try:
        subprocess.run(["node", "-e", js], check=True)
        print("wrote", pdf)
    except (OSError, subprocess.CalledProcessError) as err:
        print("PDF step skipped:", err, "- open", page, "and print to PDF")


if __name__ == "__main__":
    main()
