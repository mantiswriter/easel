"""Render survey_v3.json to SURVEY_V3.md with a reading-level check.

Reading level uses the Flesch-Kincaid grade formula with a simple
vowel-group syllable counter (stdlib only, so scores are approximate).
Run: python3 evals/persona_experiment/v3/render_survey.py
"""
import json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET_GRADE = 6.0


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def fk_grade(text):
    sents = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not sents or not words:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59


def fmt_answers(a):
    if isinstance(a, dict):
        return " / ".join(f'"{v}"' for v in a.values())
    if isinstance(a, list):
        a = " / ".join(a)
    return a.replace("declined", "Prefer not to answer").replace("not_sure", "Not sure")


def main():
    s = json.load(open(os.path.join(HERE, "survey_v3.json")))
    rows, out = [], []
    out.append("# Intake survey v3 (navigator script)\n")
    out.append("Generated from `survey_v3.json` by `render_survey.py`. Do not edit by hand.\n")
    out.append("> " + s["_about"] + "\n")
    out.append("## Opening\n")
    out.append('Say: "' + s["opener"]["text"] + '"\n')
    if s["opener"].get("note_for_navigator"):
        out.append("_Navigator:_ " + s["opener"]["note_for_navigator"] + "\n")
        rows.append(("opener", s["opener"]["text"]))
    n = 0
    for sec in s["sections"]:
        out.append("## " + sec.get("title", sec["id"]) + "\n")
        if sec.get("intro"):
            out.append(sec["intro"] + "\n")
        for q in sec["questions"]:
            n += 1
            g = fk_grade(q["text"])
            rows.append((q["id"], q["text"]))
            out.append(f"**{n}. {q['text']}**  \n")
            if q.get("group"):
                out.append(f"Group: {q['group']}  \n")
            out.append(f"Answers: {fmt_answers(q.get('answers',''))}  \n")
            out.append(f"Why we ask: {q.get('why','')}  \n")
            out.append(f"Used for: {q.get('affects','')} · Ask if: {q.get('ask_if','always')} · Reading grade ≈ {g:.1f}  \n")
            for k in ("note_for_navigator", "wording_source"):
                if q.get(k):
                    label = "Navigator" if k == "note_for_navigator" else "Wording source"
                    out.append(f"_{label}:_ {q[k]}  \n")
            out.append("")
    out.append("## Closing\n")
    out.append('Say: "' + s["closing"]["text"] + '"\n')
    rows.append(("closing", s["closing"]["text"]))

    grades = [(i, fk_grade(t)) for i, t in rows]
    allg = fk_grade(" ".join(t for _, t in rows))
    over = [(i, g) for i, g in grades if g > TARGET_GRADE + 2]
    out.append("## Reading level check\n")
    out.append(f"Flesch-Kincaid grade of all client-facing text combined: **{allg:.1f}** (target about {TARGET_GRADE:.0f}). "
               f"Median per question: {sorted(g for _, g in grades)[len(grades)//2]:.1f}. "
               "Scores are approximate (simple syllable counter, short texts).\n")
    if over:
        out.append("Questions above grade 8, to simplify next:\n")
        for i, g in over:
            out.append(f"- `{i}`: {g:.1f}")
        out.append("")
    out.append("## Design notes\n")
    out.append("""- **Needs first.** \"What would you like help with?\" comes right after language. It orders results and never changes who qualifies (checked by the needs-scramble eval in `run_v3.py`).
- **Prefer not to answer is not missing info.** It is stored as `declined`. Programs that need that answer show *declined*, not *missing info*, and the tool does not ask again. *Not sure* is kept separate and may get a gentle follow-up.
- **Trauma-informed wording.** Consent and time estimate up front, skip any question, pregnancy loss gets \"I'm sorry for your loss\" and no follow-up about why, safety questions sit with a navigator note, immigration is last and says which programs it matters for.
- **Multilingual-ready.** Language is asked first so an interpreter can join. Every question has a stable `id` so translations can key on it. Text avoids idioms and keeps one idea per sentence. Translations still need a qualified translator and back-check; none are included.
- **Validated wording.** The two food questions follow the Hunger Vital Sign (Hager et al., Pediatrics 2010), cited. Housing wording is our own, built from the McKinney-Vento categories, because PRAPARE asks users to notify NACHC before use and its terms page could not be read. See `SOURCES_RUN3.md`.
- **Skip logic.** A question is asked only if its answer could change some program's result given what is known so far (`plan_questions` in `engine_v3.py`).
""")
    open(os.path.join(HERE, "SURVEY_V3.md"), "w").write("\n".join(out))
    print(f"questions={n} overall_grade={allg:.1f} over8={len(over)}")
    for i, g in sorted(grades, key=lambda x: -x[1])[:6]:
        print(f"  {i}: {g:.1f}")


if __name__ == "__main__":
    main()
