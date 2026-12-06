# Held-out cases (SYN-HOLD-01 to 25)

25 synthetic transcripts for a fair test of any resource tool (Easel, Kaiser's directory, 211, a human navigator).
They are **held out**: nobody tunes Easel on them.

## Rules

1. **Don't tune on these.** Don't change Easel's code, prompts, data or rubric because of a result on a held-out case.
   Fixes come from other cases. Once Easel has been run on this set, the set is spent for tuning claims: write a new one.
2. **Don't edit them after the first run.** `SEALS.txt` holds the sha256 of each file, taken before any tool ran on
   them. Check it with `shasum -a 256 -c SEALS.txt` (from this folder).
3. **Synthetic only.** Fictional people. Ids start with `SYN-`.
4. Kept apart from `../cases/` on purpose, so the default harness run (and anyone tuning on it) doesn't pick them up.

## How they were written to avoid favoring Easel

- **Needs come from neutral screening tools, not Easel's categories.** The mix covers the CMS Accountable Health
  Communities (AHC) HRSN screening domains (housing, food, transportation, utilities, interpersonal safety, plus
  financial strain, employment, family and community support, education, substance use, mental health, disability)
  and common perinatal needs. Several needs are ones a perinatal-only tool may not cover well (legal help with an
  eviction, dental care, debt, disability benefits, grief support, internet). That is deliberate: a fair test
  includes what real clients ask for, not just what one tool is good at.
- **Written blind.** The transcripts were drafted by writers who were given only this brief and the file format, not
  Easel's code, data, need list or past results.
- **Staff don't name programs.** In the older cases staff often named WIC or Basic Food, which makes the answer easy
  to find. Here staff mostly ask and listen; the client's needs are in the client's own words.
- **Plain-word answer sheet.** `expected["Social Needs"]` lists needs in plain words any tool could search for, in
  the client's order (numbered) or marked "no order stated".
- **Tool-neutral focus.** `eval_focus` says what a good referral set looks like for this person, not a trap in
  Easel's extractor.
- **Spread out.** 25 different ZIPs across 23 counties, west and east, urban and rural. Rural and Eastern Washington
  are over-sampled on purpose (equal weight by region, not by population).

## Known limits

- The blueprint below was chosen by someone on the Easel team. A truly independent set would be written by someone
  outside the team. If you can, have an outside reviewer read the blueprint and the 25 files before the first run.
- 25 cases is small. Run the judge 3 times per case and report the spread.

## Blueprint

| Id | ZIP, city | Staff | Status | Needs, in the client's order | Order stated? |
|---|---|---|---|---|---|
| 01 | 98118 Seattle | Social Worker | Postpartum 2 mo | 1 legal help with an eviction notice, 2 rent help, 3 feeling low since the birth | yes |
| 02 | 98032 Kent | Community Health Worker | Pregnant 20 wk | 1 safety from a controlling partner, 2 talking to someone (counseling), 3 own bank account and money | yes |
| 03 | 98402 Tacoma | Patient Navigator | Pregnant 28 wk | 1 power shut-off notice, 2 internet or phone for video visits | yes |
| 04 | 98201 Everett | Nurse | Pregnant 12 wk | 1 help to stop drinking that is safe in pregnancy, 2 a stable place to live | yes |
| 05 | 98661 Vancouver | Community Health Worker | Pregnant 30 wk | 1 rides to prenatal visits, 2 someone to watch a 3-year-old during visits | yes |
| 06 | 99207 Spokane | Community Resource Specialist | Pregnant 22 wk | 1 a dentist for a painful tooth, 2 groceries | yes |
| 07 | 98901 Yakima | Community Health Worker | Pregnant 18 wk | 1 work after losing a seasonal job, 2 legal advice about a family member's immigration case, 3 food | yes |
| 08 | 99301 Pasco | WIC Nutritionist | Postpartum 6 wk | diapers, formula, a safe crib | no |
| 09 | 99336 Kennewick | Social Worker | Pregnant 25 wk | 1 a wheelchair-accessible apartment, 2 help applying for disability benefits | yes |
| 10 | 98801 Wenatchee | Doula | Postpartum 3 wk | 1 breastfeeding help, 2 anxiety and not sleeping | yes |
| 11 | 98837 Moses Lake | Community Resource Specialist | Postpartum 4 mo | 1 medical bills and debt collectors, 2 free tax filing | yes |
| 12 | 99362 Walla Walla | Community Health Worker | Pregnant 16 wk | 1 finishing a GED, 2 child care once the baby comes | yes |
| 13 | 98226 Bellingham | Social Worker | Pregnant 34 wk | 1 a shelter that takes couples (sleeping in a car), 2 somewhere to shower and wash clothes | yes |
| 14 | 98273 Mount Vernon | Community Health Worker | Pregnant 10 wk | prenatal care with no insurance, food | no |
| 15 | 98502 Olympia | Patient Navigator | Pregnant 26 wk | 1 meeting other parents (new to town, partner deployed), 2 help for military families | yes |
| 16 | 98520 Aberdeen | Nurse | Pregnant 20 wk | 1 a methadone clinic closer to home, 2 rides to it | yes |
| 17 | 98362 Port Angeles | Social Worker | Postpartum 3 wk (stillbirth) | 1 grief support, 2 help paying for the funeral | yes |
| 18 | 98632 Longview | Community Health Worker | Pregnant 14 wk, age 16 | 1 staying in school, 2 child care after the birth | yes |
| 19 | 98926 Ellensburg | Community Resource Specialist | Pregnant 24 wk | food, family housing as a college student | no |
| 20 | 99163 Pullman | Patient Navigator | Pregnant 32 wk | 1 low-cost prenatal care (spouse of an international student), 2 a car seat | yes |
| 21 | 98003 Federal Way | Nurse | Postpartum 5 wk (twins) | 1 help at home and sleep, 2 a breast pump | yes |
| 22 | 98366 Port Orchard | Community Health Worker | Postpartum 10 wk | 1 infant child care to go back to work, 2 paid leave questions | yes |
| 23 | 98584 Shelton | Community Health Worker | Pregnant 29 wk | heat (propane running out), food | no |
| 24 | 99114 Colville | Nurse | Pregnant 33 wk | 1 a place to stay near the hospital for the birth (2 hours away), 2 gas money | yes |
| 25 | 98840 Okanogan | Social Worker | Postpartum 3 mo | 1 keeping a new address secret from a stalking ex-partner, 2 a new phone | yes |
