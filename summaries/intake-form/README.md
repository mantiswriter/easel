# Intake form (printable)

**[intake-form.pdf](intake-form.pdf)**: the current intake form as a navigator sees it, for sharing with people who
don't read code. 33 questions in 12 sections, in the order they are asked, with:

- each question's wording and its answer choices as checkboxes
- when it is asked (always, only in some situations, or optional) and which answers mean "prefer not to say" or "not sure"
- why we ask, and whether the answer decides eligibility or only changes the order of results
- navigator notes, the opening and closing script
- an appendix mapping each question to its field code and stored values

As of 2026-12-05, after PRs 40 and 41 (dropped fields, one income question, car / transit / none transportation,
"Social needs" and "Identity-matched care preferences" groups, 9 new help choices).

## Rebuild

```
python3 summaries/intake-form/make_pdf.py
```

Everything comes from `evals/persona_experiment/v3/survey_v3.json` (wording) and `docs/intake-fields.md` (codes), so
re-run it after any survey change. It writes `intake-form.html` and prints it to PDF with the container's Playwright;
without Playwright, open the HTML in a browser and print to PDF.

## Differences from the demo screen

The spoken survey and the demo's confirm-the-form screen (`web/demo/fields.py`) mostly match. Where they don't:

- **ZIP code and county** are on the demo screen but not in the spoken survey. They are included here as question 11,
  marked "Navigator fills in".
- The demo's health list also has gestational diabetes and "Not safe at home"; the survey leaves those out on purpose
  (safety is not asked in front of others).
- The demo's help list lacks "Repairs or safety problems at home", and the demo asks safety needs as checkboxes
  (confidential address, women staff) where the survey asks one open question.
