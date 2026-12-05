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

Answers: Food / A safe place to live / Health insurance / Money for bills / Child care / Rides (to appointments, work or errands) / Diapers and baby supplies / Heat or electric bills / Phone or internet / Feeling stressed, sad or worried / Time off work for the baby / Support during pregnancy or with a new baby / My child's health needs / Disability support (for me or my child) / Feeling lonely or want to meet other parents / Caring for a family member (caregiver support) / Pet food or vet care / Finding a job or job training / GED, school or English classes / Trouble paying for basics, budgeting or free tax help / Legal help / Clothing or household items / Repairs or safety problems at home / Nothing right now / Prefer not to answer  

Why we ask: So we show you the help you asked for first.  

Used for: order of results only · Ask if: always · Reading grade ≈ 0.6  

_Navigator:_ 'Nothing right now' (none_right_now) is a real answer, not missing info, and is different from 'Prefer not to answer'. It can't be picked together with other needs.  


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


**12. How hard is it for you to pay for the very basics like food, housing, medical care, and heating? Would you say it is very hard, somewhat hard, or not hard at all?**  

Answers: "Very hard" / "Somewhat hard" / "Not hard at all" / "Prefer not to answer"  

Why we ask: So we can show help with money and bills first.  

Used for: order of results only · Ask if: 'Money for bills' not already picked · Reading grade ≈ 5.9  

_Wording source:_ AHC HRSN financial strain item, used as published (Hall et al., 'Race and Financial Strain are Independent Correlates of Sleep in Midlife Women: The SWAN Sleep Study', Sleep 2009). Positive (screened need financial_strain) if very hard or somewhat hard. AHC HRSN Screening Tool citation table, CMS (cms.gov/priorities/innovation/media/document/ahcm-screening-tool-citation): use outside the AHC Model is allowed 'as long as they cite the item appropriately'; no notification required.  


**13. In the last 12 months, did you worry that your food would run out before you got money to buy more? Was that often true, sometimes true, or never true?**  

Answers: often / sometimes / never / Prefer not to answer  

Why we ask: So we can point you to food help first.  

Used for: order of results only · Ask if: 'Food' not already picked · Reading grade ≈ 5.1  

_Wording source:_ Hunger Vital Sign item 1 (Hager et al., Pediatrics 2010), adapted to first person and spoken form. Original: 'Within the past 12 months we worried whether our food would run out before we got money to buy more.' Positive if often or sometimes true. Cite when used.  


**14. In the last 12 months, did the food you bought run out, and you didn't have money to get more? Was that often true, sometimes true, or never true?**  

Answers: often / sometimes / never / Prefer not to answer  

Why we ask: So we can point you to food help first.  

Used for: order of results only · Ask if: 'Food' not already picked, and the first food question was 'never' or skipped (either item makes the screen positive) · Reading grade ≈ 4.2  

_Wording source:_ Hunger Vital Sign item 2 (Hager et al., 2010), adapted. Original: 'Within the past 12 months the food we bought just didn't last and we didn't have money to get more.'  


## Home and getting around

**15. Which best describes where you're staying now?**  

Answers: "My own place (I rent or own)" / "My own place, but I'm worried about losing it" / "With family or friends because I can't afford my own place" / "A shelter" / "A hotel or motel" / "No steady place (car, outside, moving around)" / "Prefer not to answer"  

Why we ask: Some programs give priority to families without a stable home, including families staying with others.  

Used for: eligibility (Early Head Start priority, free child care) and order of results · Ask if: always · Reading grade ≈ 2.3  

_Wording source:_ Our own wording. The answer categories follow the McKinney-Vento definition used by Head Start ('sharing the housing of other persons due to loss of housing, economic hardship, or a similar reason'). We did not copy PRAPARE's housing item: its use requires notifying NACHC first.  


**16. In the last 12 months, was there a time you could not pay your rent or mortgage on time?**  

Answers: "Yes" / "No" / "I don't pay rent or a mortgage" / "Prefer not to answer"  

Why we ask: Some programs help with back rent and can stop an eviction.  

Used for: order of results only · Ask if: housing_status is stable or at_risk, and 'A safe place to live' not already picked · Reading grade ≈ 3.9  

_Wording source:_ Our own wording, written for this survey.  


**17. Think about the place you live. Do you have problems with any of the following? Pick all that apply.**  

Answers: "Pests such as bugs, ants, or mice" / "Mold" / "Lead paint or pipes" / "Lack of heat" / "Oven or stove not working" / "Smoke detectors missing or not working" / "Water leaks" / "None of the above" / "Prefer not to answer"  

Why we ask: Some programs fix homes for free, and lead or no heat can harm a baby.  

Used for: order of results only · Ask if: housing_status is not shelter or no_steady_place · Reading grade ≈ 2.4  

_Navigator:_ If lead is picked and there is a child under 6 or a pregnancy, mention that a doctor can order a blood lead test.  

_Wording source:_ AHC HRSN living situation item 2, used as published (Nuruzzaman et al., 'Making the Social Determinants of Health a Routine Part of Medical Care', J Health Care Poor Underserved 2015). Any answer other than none/declined adds screened need home_repair_safety. AHC HRSN Screening Tool citation table, CMS (cms.gov/priorities/innovation/media/document/ahcm-screening-tool-citation): use outside the AHC Model is allowed 'as long as they cite the item appropriately'; no notification required.  


**18. In the last 12 months, did you miss a doctor visit or get your medicine late because you had no ride?**  

Answers: yes / no / Prefer not to answer  

Why we ask: Apple Health can cover rides to medical visits. Many people don't know this.  

Used for: order of results only · Ask if: 'Rides' not already picked · Reading grade ≈ 7.0  

_Wording source:_ Our own wording. PRAPARE's transportation item needs NACHC notification before use, so we did not copy it.  


**19. In the last 12 months, did you miss work, school, or a trip for things you need, like groceries, because you had no ride?**  

Answers: yes / no / Prefer not to answer  

Why we ask: Some places give free or low-cost bus passes and rides.  

Used for: order of results only · Ask if: 'Rides' not already picked · Reading grade ≈ 6.7  

_Wording source:_ Our own wording. PRAPARE's transportation item needs NACHC notification before use, so we did not copy it.  


## Health coverage, benefits and work

**20. Do you or anyone in your home get any of these now?**  

Answers: Apple Health (Medicaid) / Basic Food (EBT) / WIC / TANF cash / SSI / Public housing or Section 8 / None / Prefer not to answer  

Why we ask: If you already get one, you may qualify for others faster.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.9  


**21. What health insurance do you have now?**  

Answers: Apple Health (Medicaid) / Through a job or bought myself / Other / None / Not sure / Prefer not to answer  

Why we ask: To see if you can get coverage or extra services.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.3  


**22. Does your baby have health insurance? Which kind?**  

Answers: Apple Health / Other / None / Not sure / Prefer not to answer  

Why we ask: Your baby may qualify even if you don't.  

Used for: eligibility · Ask if: postpartum, and only if it could change a result · Reading grade ≈ 2.2  


**23. Are you working or in school right now?**  

Answers: Full time / Part time / More than one job / Self-employed / In school / Not working right now / Prefer not to answer  

Why we ask: For paid leave and child care help.  

Used for: eligibility · Ask if: always · Reading grade ≈ 0.8  


**24. About how many hours a week have you worked over the last year? Count all jobs.**  

Answers: hours per week x weeks (the tool converts) | Not sure | Prefer not to answer  

Why we ask: Paid leave needs about 16 hours a week over a year.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 2.3  


**25. Did you sign up for Washington Paid Leave as a self-employed person?**  

Answers: yes / no / Not sure  

Why we ask: Self-employed people are covered only if they signed up.  

Used for: eligibility · Ask if: employment = self-employed · Reading grade ≈ 4.9  


## Health

**26. Do any of your kids have a health problem or disability that needs extra care?**  

Answers: yes / no / Not sure / Prefer not to answer  

Why we ask: There are local coordinators who help families with this, at no cost.  

Used for: eligibility (CYSHCN referral) and order · Ask if: has children or a baby · Reading grade ≈ 7.6  


**27. Are you breastfeeding or giving breast milk?**  

Answers: yes / no / Not sure / Prefer not to answer  

Why we ask: WIC can support you longer if you are.  

Used for: eligibility (rarely) · Ask if: postpartum, and only if it could change a result · Reading grade ≈ 4.0  


**28. Is this your first baby?**  

Answers: yes / no / Prefer not to answer  

Why we ask: Some home-visit programs are for first-time parents.  

Used for: eligibility · Ask if: only if the answer could change a result · Reading grade ≈ 0.5  


**29. Do any of these apply to you? You can skip this.**  

Answers: High blood pressure / Diabetes / A high-risk pregnancy / Feeling depressed or anxious / Help with alcohol or drugs / Prefer not to answer  

Why we ask: To connect you with support that fits.  

Used for: order of results only · Ask if: only if the answer could change a result · Reading grade ≈ 0.5  

_Navigator:_ Don't ask about violence at home in front of others. If the client raises safety, use your agency's safety protocol.  


## About you

**30. How old are you?**  

Answers: number | Prefer not to answer  

Why we ask: Rules can be different for people under 18.  

Used for: flags only · Ask if: only if the answer could change a result · Reading grade ≈ -2.2  


**31. Do you live with a parent or guardian?**  

Answers: yes / no / Prefer not to answer  

Why we ask: It changes whose income counts.  

Used for: eligibility (flag) · Ask if: age under 18 · Reading grade ≈ 2.3  


**32. This last one is optional. Some programs ask about immigration status. Apple Health for pregnancy, WIC and many others do not. Would you like to tell us your status?**  

Answers: U.S. citizen / Green card 5+ years / Green card under 5 years / Refugee or asylee / Other lawful status / DACA / Undocumented / Prefer not to answer  

Why we ask: It matters only for Basic Food and cash help. We never share it.  

Used for: eligibility (Basic Food, PWA, TANF only) · Ask if: only if the answer could change a result; always last · Reading grade ≈ 4.7  


## How you want help

**33. How would you like to get help with this?**  

Answers: "I'd like someone to call me" / "Text me the next steps" / "I'll call the places myself" / "I'll look online myself" / "Prefer not to answer"  

Why we ask: So we follow up the way that works for you.  

Used for: follow-up only; never eligibility or order · Ask if: help_wanted is not none_right_now · Reading grade ≈ -0.3  

_Navigator:_ Ask for a phone number only in a real deployment. This project stores no real contact details.  

_Wording source:_ Our own wording.  


## Optional: what makes a program a good fit

**34. Is there anything that would make a place feel safe or right for you? For example: faith-based or not, LGBTQ-friendly staff, food needs, or keeping your address private.**  

Answers: free choice | skip  

Why we ask: To sort programs. It never changes what you qualify for.  

Used for: ranking only · Ask if: optional · Reading grade ≈ 5.6  


**35. Would you like services for a specific community? You can pick more than one, or skip.**  

Answers: pick any: Black or African American | African immigrant or refugee | Ethiopian | Eritrean | Somali | Latino/a/x or Hispanic | Indigenous from Mexico or Central America (e.g. Mam, Mixteco) | American Indian or Alaska Native | Asian or Asian American | Chinese | Filipino/a/x | Korean | Vietnamese | South Asian (e.g. Punjabi) | Native Hawaiian or Pacific Islander | Marshallese | Middle Eastern or North African | Afghan | Immigrant or refugee (any country) | Deaf or hard of hearing | skip  

Why we ask: Some programs are run for a particular community. This only moves those programs up your list. It never changes what you qualify for, and we never guess it.  

Used for: ranking only · Ask if: optional · Reading grade ≈ 4.5  


**36. Do you have a disability, or are you neurodivergent? This is optional. You can pick more than one, or skip.**  

Answers: pick any: Autistic or neurodivergent (e.g. ADHD) | Deaf, hard of hearing or DeafBlind | Blind or low vision | Physical or mobility disability | Intellectual or developmental disability | Mental health condition | Brain injury | Chronic illness or chronic pain | Another disability | No | skip  

Why we ask: Some programs are run by and for disabled people, and some are for one kind of disability. This only moves those programs up your list and adds disability services. It never changes what you qualify for, and we never guess it.  

Used for: ranking only · Ask if: optional · Reading grade ≈ 4.7  


**37. What is the easiest way for you to reach a service: a phone call, text or online, or in person?**  

Answers: pick any: Phone call | Text, email or online | In person | skip  

Why we ask: Some people would rather not make phone calls. We move services you can reach your way up the list.  

Used for: ranking only · Ask if: optional · Reading grade ≈ 6.4  


## Closing

Say: "Thank you. Here are the top next steps for you. I can text them to you with the official websites, so you know they're real. I'll check in with you on the dates we set."

## Reading level check

Flesch-Kincaid grade of all client-facing text combined: **3.2** (target about 6). Median per question: 3.1. Scores are approximate (simple syllable counter, short texts).

## Design notes

- **Needs first.** "What would you like help with?" comes right after language. It orders results and never changes who qualifies (checked by the needs-scramble eval in `run_v3.py`).
- **Prefer not to answer is not missing info.** It is stored as `declined`. Programs that need that answer show *declined*, not *missing info*, and the tool does not ask again. *Not sure* is kept separate and may get a gentle follow-up.
- **Trauma-informed wording.** Consent and time estimate up front, skip any question, pregnancy loss gets "I'm sorry for your loss" and no follow-up about why, safety questions sit with a navigator note, immigration is last and says which programs it matters for.
- **Multilingual-ready.** Language is asked first so an interpreter can join. Every question has a stable `id` so translations can key on it. Text avoids idioms and keeps one idea per sentence. Translations still need a qualified translator and back-check; none are included.
- **Validated wording.** The two food questions follow the Hunger Vital Sign (Hager et al., Pediatrics 2010), cited. Housing wording is our own, built from the McKinney-Vento categories, because PRAPARE asks users to notify NACHC before use and its terms page could not be read. See `SOURCES_RUN3.md`.
- **Skip logic.** A question is asked only if its answer could change some program's result given what is known so far (`plan_questions` in `engine_v3.py`).
