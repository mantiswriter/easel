# Intake survey v3 (navigator script)

Generated from `survey_v3.json` by `render_survey.py`. Do not edit by hand.

> Survey v3 for the eligibility navigator. A navigator reads it aloud by phone or in person, or the client fills it in on a phone. Every question offers 'Prefer not to answer' (stored as 'declined'), which is never treated as missing info. 'Not sure' is stored as 'not_sure' and may prompt a gentle follow-up. Each question has an id so it can be translated. The navigator's language comes first so an interpreter can join before anything else. Synthetic-data project: no real client answers are stored here.

## Opening

Say: "I'm going to ask some questions to find programs that can help you and your family. It takes about 10 minutes. You can skip any question. Your answers are private and are only used to find help. We can update them any time your situation changes."

_Navigator:_ Ask permission before starting. If the client seems upset, pause and offer to continue later.

## Language

**1. What language would you like to use today?**  

Answers: English / Spanish / Vietnamese / Russian / Ukrainian / Somali / Chinese / Tagalog / Marshallese / Other / Prefer not to answer  

Why we ask: So we can get you an interpreter at no cost.  

Used for: interpreter only; never eligibility · Ask if: always · Reading grade ≈ 2.3  


## What you'd like help with

**2. What would you like help with today? Pick as many as you want.**  

Answers: Food / A safe place to live / Health insurance / Money for bills / Child care / Rides to appointments / Diapers and baby supplies / Heat or electric bills / Phone or internet / Feeling stressed, sad or worried / Time off work for the baby / Support during pregnancy or with a new baby / My child's health needs / Prefer not to answer  

Why we ask: So we show you the help you asked for first.  

Used for: order of results only · Ask if: always · Reading grade ≈ 0.6  


## Pregnancy and baby

**3. Are you pregnant now, or have you been pregnant in the last year?**  

Answers: "I'm pregnant now" / "I had a baby in the last year" / "My pregnancy ended in the last year, without a birth" / "No" / "Not sure" / "Prefer not to answer"  

Why we ask: Many programs are for pregnancy and the year after.  

Used for: eligibility · Ask if: always · Reading grade ≈ 3.1  

_Navigator:_ Pregnancy loss: say 'I'm sorry for your loss.' Coverage after a pregnancy ends still applies. Don't ask about the reason.  


**4. When is your baby due? A month is fine.**  

Answers: date | Not sure | Prefer not to answer  

Why we ask: Some programs have deadlines tied to your due date.  

Used for: eligibility, follow-up dates · Ask if: pregnancy_status = pregnant · Reading grade ≈ -0.7  


**5. What is your baby's birth date?**  

Answers: date | Prefer not to answer  

Why we ask: Some help lasts for the baby's first year.  

Used for: eligibility, follow-up dates · Ask if: pregnancy_status = postpartum · Reading grade ≈ 0.5  


**6. About when did your pregnancy end? A month is fine.**  

Answers: date | Prefer not to answer  

Why we ask: Health coverage can continue for a year after.  

Used for: eligibility · Ask if: pregnancy_status = pregnancy_ended_no_birth · Reading grade ≈ 1.7  


**7. Are you expecting one baby, or twins or more?**  

Answers: One / Twins or more / Not sure  

Why we ask: It can change income limits.  

Used for: eligibility (rarely) · Ask if: pregnant, and only if the answer could change a result · Reading grade ≈ 3.7  


## Your household

**8. How many adults live with you and share money or food, counting you?**  

Answers: number | Prefer not to answer  

Why we ask: Programs count your household in different ways. We do the math for you.  

Used for: eligibility · Ask if: always · Reading grade ≈ 4.9  


**9. How old are the children who live with you? Don't count a baby you're expecting.**  

Answers: list of ages | none | Not sure | Prefer not to answer  

Why we ask: Some help is for children of certain ages.  

Used for: eligibility · Ask if: always · Reading grade ≈ 2.3  


## Money

**10. About how much does your household earn from work each month, before taxes?**  

Answers: dollars | Not sure | Prefer not to answer  

Why we ask: Most programs have income limits. A close guess is OK.  

Used for: eligibility · Ask if: always · Reading grade ≈ 5.8  

_Navigator:_ If the answer is close to a limit (the tool shows this), double-check it with the client.  


**11. Does anyone get other money each month? This can be child support, help when out of work, or disability pay. About how much?**  

Answers: dollars | none | Not sure | Prefer not to answer  

Why we ask: Some programs count it.  

Used for: eligibility · Ask if: always · Reading grade ≈ 3.8  


**12. In the last 12 months, did you worry that your food would run out before you got money to buy more? Was that often true, sometimes true, or never true?**  

Answers: often / sometimes / never / Prefer not to answer  

Why we ask: So we can point you to food help first.  

Used for: order of results only · Ask if: 'Food' not already picked · Reading grade ≈ 5.1  

_Wording source:_ Hunger Vital Sign item 1 (Hager et al., Pediatrics 2010), adapted to first person and spoken form. Original: 'Within the past 12 months we worried whether our food would run out before we got money to buy more.' Positive if often or sometimes true. Cite when used.  


**13. In the last 12 months, did the food you bought run out, and you didn't have money to get more? Was that often true, sometimes true, or never true?**  

Answers: often / sometimes / never / Prefer not to answer  

Why we ask: So we can point you to food help first.  

Used for: order of results only · Ask if: 'Food' not already picked, and the first food question was 'never' or skipped (either item makes the screen positive) · Reading grade ≈ 4.2  

_Wording source:_ Hunger Vital Sign item 2 (Hager et al., 2010), adapted. Original: 'Within the past 12 months the food we bought just didn't last and we didn't have money to get more.'  


## Home and getting around

**14. Which best describes where you're staying now?**  

Answers: "My own place (I rent or own)" / "My own place, but I'm worried about losing it" / "With family or friends because I can't afford my own place" / "A shelter" / "A hotel or motel" / "No steady place (car, outside, moving around)" / "Prefer not to answer"  

Why we ask: Some programs give priority to families without a stable home, including families staying with others.  

Used for: eligibility (Early Head Start priority, free child care) and order of results · Ask if: always · Reading grade ≈ 2.3  

_Wording source:_ Our own wording. The answer categories follow the McKinney-Vento definition used by Head Start ('sharing the housing of other persons due to loss of housing, economic hardship, or a similar reason'). We did not copy PRAPARE's housing item: its use requires notifying NACHC first.  


**15. In the last 12 months, did you miss a doctor visit or other trip you needed because you had no ride?**  

Answers: yes / no / Prefer not to answer  

Why we ask: Apple Health can cover rides to medical visits. Many people don't know this.  

Used for: order of results only · Ask if: 'Rides' not already picked · Reading grade ≈ 7.0  

_Wording source:_ Our own wording. PRAPARE's transportation item needs NACHC notification before use, so we did not copy it.  


## Health coverage, benefits and work

**16. Do you or anyone in your home get any of these now?**  

Answers: Apple Health (Medicaid) / Basic Food (EBT) / WIC / TANF cash / SSI / Public housing or Section 8 / None / Prefer not to answer  

Why we ask: If you already get one, you may qualify for others faster.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.9  


**17. What health insurance do you have now?**  

Answers: Apple Health (Medicaid) / Through a job or bought myself / Other / None / Not sure / Prefer not to answer  

Why we ask: To see if you can get coverage or extra services.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.3  


**18. Does your baby have health insurance? Which kind?**  

Answers: Apple Health / Other / None / Not sure / Prefer not to answer  

Why we ask: Your baby may qualify even if you don't.  

Used for: eligibility · Ask if: postpartum, and only if it could change a result · Reading grade ≈ 2.2  


**19. Are you working or in school right now?**  

Answers: Full time / Part time / More than one job / Self-employed / In school / Not working right now / Prefer not to answer  

Why we ask: For paid leave and child care help.  

Used for: eligibility · Ask if: always · Reading grade ≈ 0.8  


**20. About how many hours a week have you worked over the last year? Count all jobs.**  

Answers: hours per week x weeks (the tool converts) | Not sure | Prefer not to answer  

Why we ask: Paid leave needs about 16 hours a week over a year.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.3  


**21. Did you sign up for Washington Paid Leave as a self-employed person?**  

Answers: yes / no / Not sure  

Why we ask: Self-employed people are covered only if they signed up.  

Used for: eligibility · Ask if: employment = self-employed · Reading grade ≈ 4.9  


## Health

**22. Do any of your kids have a health problem or disability that needs extra care?**  

Answers: yes / no / Not sure / Prefer not to answer  

Why we ask: There are local coordinators who help families with this, at no cost.  

Used for: eligibility (CYSHCN referral) and order · Ask if: has children or a baby · Reading grade ≈ 7.6  


**23. Are you breastfeeding or giving breast milk?**  

Answers: yes / no / Not sure / Prefer not to answer  

Why we ask: WIC can support you longer if you are.  

Used for: eligibility (rarely) · Ask if: postpartum, and only if it could change a result · Reading grade ≈ 4.0  


**24. Is this your first baby?**  

Answers: yes / no / Prefer not to answer  

Why we ask: Some home-visit programs are for first-time parents.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 0.5  


**25. Do any of these apply to you? You can skip this.**  

Answers: High blood pressure / Diabetes / A high-risk pregnancy / Feeling depressed or anxious / Help with alcohol or drugs / Prefer not to answer  

Why we ask: To connect you with support that fits.  

Used for: order of results only · Ask if: only if the answer could change a result · Reading grade ≈ 0.5  

_Navigator:_ Don't ask about violence at home in front of others. If the client raises safety, use your agency's safety protocol.  


## About you

**26. How old are you?**  

Answers: number | Prefer not to answer  

Why we ask: Rules can be different for people under 18.  

Used for: flags only · Ask if: only if the answer could change a result · Reading grade ≈ -2.2  


**27. Do you live with a parent or guardian?**  

Answers: yes / no / Prefer not to answer  

Why we ask: It changes whose income counts.  

Used for: eligibility (flag) · Ask if: age under 18 · Reading grade ≈ 2.3  


**28. This last one is optional. Some programs ask about immigration status. Apple Health for pregnancy, WIC and many others do not. Would you like to tell us your status?**  

Answers: U.S. citizen / Green card 5+ years / Green card under 5 years / Refugee or asylee / Other lawful status / DACA / Undocumented / Prefer not to answer  

Why we ask: It matters only for Basic Food and cash help. We never share it.  

Used for: eligibility (Basic Food, PWA, TANF only) · Ask if: only if the answer could change a result; always last · Reading grade ≈ 4.7  


## Optional: what makes a program a good fit

**29. Is there anything that would make a place feel safe or right for you? For example: faith-based or not, LGBTQ-friendly staff, food needs, or keeping your address private.**  

Answers: free choice | skip  

Why we ask: To sort programs. It never changes what you qualify for.  

Used for: ranking only · Ask if: optional · Reading grade ≈ 5.6  


## Closing

Say: "Thank you. Here are the top next steps for you. I can text them to you with the official websites, so you know they're real. I'll check in with you on the dates we set."

## Reading level check

Flesch-Kincaid grade of all client-facing text combined: **3.1** (target about 6). Median per question: 2.3. Scores are approximate (simple syllable counter, short texts).

## Design notes

- **Needs first.** "What would you like help with?" comes right after language. It orders results and never changes who qualifies (checked by the needs-scramble eval in `run_v3.py`).
- **Prefer not to answer is not missing info.** It is stored as `declined`. Programs that need that answer show *declined*, not *missing info*, and the tool does not ask again. *Not sure* is kept separate and may get a gentle follow-up.
- **Trauma-informed wording.** Consent and time estimate up front, skip any question, pregnancy loss gets "I'm sorry for your loss" and no follow-up about why, safety questions sit with a navigator note, immigration is last and says which programs it matters for.
- **Multilingual-ready.** Language is asked first so an interpreter can join. Every question has a stable `id` so translations can key on it. Text avoids idioms and keeps one idea per sentence. Translations still need a qualified translator and back-check; none are included.
- **Validated wording.** The two food questions follow the Hunger Vital Sign (Hager et al., Pediatrics 2010), cited. Housing wording is our own, built from the McKinney-Vento categories, because PRAPARE asks users to notify NACHC before use and its terms page could not be read. See `SOURCES_RUN3.md`.
- **Skip logic.** A question is asked only if its answer could change some program's result given what is known so far (`plan_questions` in `engine_v3.py`).
