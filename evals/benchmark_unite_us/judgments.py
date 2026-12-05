"""Rater judgments for the parts of the rubric that need reading: need match and eligibility.

Keyed by (case_id, item name) so the same listing gets the same score whichever tool returned it. Made from the
label-shuffled sheet (scoring_sheet.md), against the case facts in extractions.json and the program rules we cite.
  N  need match    2 = directly serves a need the patient asked for; 1 = related, partial or only a screened /
                   unasked need; 0 = does not serve their needs
  E  eligibility   2 = the person very likely qualifies; 1 = unclear from what is known; 0 = clearly does not
  needs           which asked needs the item substantively serves (used for "% of asked needs covered")
  note            why, when not obvious
Rater: Claude (the same session that ran the searches). Not a true blind; a human second rating is recommended.
"""

J = {
 # AMB-01 Somali, 31 wk, Apple Health + Basic Food, doubled up, Rainier Valley, bus
 ("AMB-01", "PHSKC-Odessa Brown-Othello"): (2, 2, "food;baby_supplies", "WIC clinic; pregnant, on Apple Health = adjunctive WIC eligibility"),
 ("AMB-01", "Help Me Grow Washington Hotline"): (1, 2, "", "statewide referral line, not a direct resource"),
 ("AMB-01", "Global Solidarity Network Seattle"): (1, 1, "", "mutual aid in Shoreline, by appointment; our record has no map point and was placed at the county centre"),
 ("AMB-01", "Senior Nutrition Project's Food Pantry Offered By Filipino Community Of Seattle"): (2, 1, "food", "senior nutrition project; says it welcomes all, unclear"),
 ("AMB-01", "Housing Search Assistance"): (2, 2, "housing", ""),
 ("AMB-01", "Support Services Offered By Catholic Community Services' Pregnancy program"): (2, 2, "baby_supplies", "for pregnant or parenting clients"),
 # AMB-02 Yakima, undocumented, 8 wk postpartum, coverage for herself, child care for 4-year-old
 ("AMB-02", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", "Spanish line; can check postpartum coverage"),
 ("AMB-02", "Castlevale Head Start"): (2, 2, "childcare", "4-year-old; 2200/mo for 6 is under 100% FPL; status not asked by Head Start"),
 ("AMB-02", "People for People"): (1, 1, "", "ride broker; screened need only; needs active Apple Health"),
 ("AMB-02", "Foundational Community Supports / FCS Supported Housing"): (0, 0, "", "Medicaid supportive housing / employment for people with behavioral health needs"),
 ("AMB-02", "Youth Mentoring"): (0, 0, "", "for youth"),
 ("AMB-02", "The Governor's Opportunity for Supportive Housing (GOSH)"): (0, 0, "", "for people leaving state psychiatric hospitals"),
 ("AMB-02", "Health Care Coverage Assistance"): (2, 2, "health_coverage", ""),
 ("AMB-02", "Preschool"): (2, 2, "childcare", "ages 2 to 4.9"),
 ("AMB-02", "Benefit Navigation: Apple Health/Medicaid Renewal/Enrollment"): (2, 2, "health_coverage", ""),
 # AMB-03 Spokane, 24, pregnant 10 wk, uninsured, no car
 ("AMB-03", "CHAS Health at Rogers High School"): (1, 1, "health_coverage", "school-based clinic; mainly students"),
 ("AMB-03", "Special Mobility Services"): (2, 1, "transportation", "Apple Health ride broker: usable only once she is enrolled"),
 ("AMB-03", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", ""),
 ("AMB-03", "Health Care Coverage Assistance"): (2, 2, "health_coverage", ""),
 ("AMB-03", "K through 6th Grade"): (0, 0, "", "ages 5 to 11"),
 ("AMB-03", "Medicare Assistance"): (0, 0, "", "Medicare; ZIP 99201 only"),
 ("AMB-03", "The Community Shuttle"): (2, 1, "transportation", "shuttle area unknown"),
 ("AMB-03", "Health and Wellness"): (2, 2, "health_coverage", ""),
 # AMB-04 Omak, postpartum depression, phone only, electric bill
 ("AMB-04", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-04", "FHC Omak Dental Clinic"): (0, 2, "", "dental clinic for emotional support / utilities"),
 ("AMB-04", "Colville Confederated Tribes-Omak"): (1, 1, "", "tribal WIC clinic; food not asked"),
 ("AMB-04", "Family Health Centers"): (2, 2, "emotional_support", "FQHC behavioral health"),
 ("AMB-04", "Low-Income Emergency Assistance Program (LIHEAP)"): (2, 2, "utilities", "3400/mo for 6 is under the LIHEAP limit"),
 ("AMB-04", "School-Based Services Program"): (0, 0, "", "school-based, for students"),
 ("AMB-04", "Mental Health Services"): (2, 2, "emotional_support", ""),
 # AMB-05 Tacoma, LGBTQ couple, private insurance, doula/class, perinatal therapist, PFML (self-employed)
 ("AMB-05", "Fern Infant Feeding And Wellness"): (1, 2, "", "lactation and midwifery; not a doula or class"),
 ("AMB-05", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-05", "Adonai Counseling and Employment"): (1, 1, "", "general agency tagged for parenting support"),
 ("AMB-05", "Outpatient Treatment For Expectant Mothers"): (0, 0, "", "substance use treatment; she has anxiety, no SUD"),
 ("AMB-05", "Mental & Emotional Health Services"): (2, 2, "emotional_support", ""),
 ("AMB-05", "Women's Health Care"): (1, 2, "", "prenatal medical care, not a doula or class"),
 ("AMB-05", "Parenting Support Services Offered By Care Net Pregnancy & Family Services"): (1, 2, "pregnancy_and_parenting_support", "classes; faith-based pregnancy center, affirming status not stated"),
 ("AMB-05", "Nurse-Family Partnership"): (2, 0, "pregnancy_and_parenting_support", "NFP needs low income / Apple Health; 7500/mo with private insurance"),
 # AMB-06 Kent, Vietnamese, self-employed (no PFML opt-in), money
 ("AMB-06", "Help Me Grow Washington Hotline"): (1, 2, "", "can screen for benefits"),
 ("AMB-06", "Bezos Academy"): (0, 0, "", "free preschool ages 3-5; her kids are 6, 12, 15; child care not asked"),
 ("AMB-06", "Social Treatment Opportunity Programs ((STOP) Kent)"): (0, 0, "", "substance use treatment"),
 ("AMB-06", "Supportive Services for Veteran Families (SSVF)"): (0, 0, "", "veterans"),
 ("AMB-06", "Adoption Support Program"): (0, 0, "", "adoptive families"),
 ("AMB-06", "Victim Assistance Restitution Offered By King County Prosecuting Attorney"): (0, 0, "", "crime victims"),
 ("AMB-06", "Shared Bread"): (2, 1, "money", "emergency financial help; requirements not shown"),
 # AMB-07 Everett, Ukrainian parolee, 3 wk postpartum, diapers, phone/internet, baby coverage
 ("AMB-07", "Everett High School"): (1, 1, "health_coverage", "school-based clinic"),
 ("AMB-07", "Sea MAR CHC-Everett"): (1, 2, "", "WIC clinic: formula and food, not diapers"),
 ("AMB-07", "Bayside Birth"): (0, 2, "", "midwife; not an asked need"),
 ("AMB-07", "Pathway of Hope"): (1, 1, "", "Salvation Army case management"),
 ("AMB-07", "Free or low-cost internet access"): (2, 2, "phone_internet", ""),
 ("AMB-07", "Black Crime Victim Services"): (0, 0, "", "crime victims"),
 ("AMB-07", "Material Goods"): (2, 2, "baby_supplies", ""),
 ("AMB-07", "Medical Case Management"): (1, 1, "", "Lifelong medical case management"),
 # AMB-08 Pasco, Spanish, pregnant, food, child care for 3-year-old, rides
 ("AMB-08", "Help Me Grow Washington Hotline"): (2, 2, "food", "Spanish; WIC/food referral"),
 ("AMB-08", "Day 1 Academies Org"): (2, 2, "childcare", "Bezos Academy free preschool, ages 3-5"),
 ("AMB-08", "People for People"): (2, 2, "transportation", "Apple Health ride broker; she has Apple Health"),
 ("AMB-08", "Boys And Girls Club Benton/Franklin Counties - Food Pantry"): (2, 2, "food", ""),
 ("AMB-08", "Child Care Aware of Eastern Washington/Early Achievers"): (2, 2, "childcare", "child care referral"),
 ("AMB-08", "Home Health Care"): (0, 0, "", "home health agency"),
 ("AMB-08", "Fixed Bus Route"): (1, 2, "transportation", "fixed route bus; she needs rides"),
 # AMB-09 Bellingham, 19, pregnant, home visiting, own coverage
 ("AMB-09", "UCNW 218 Unity"): (2, 2, "health_coverage", "health center with enrollment help"),
 ("AMB-09", "Bellingham Birth Center, Inc, Ps"): (1, 2, "", "birth center; not home visiting"),
 ("AMB-09", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", ""),
 ("AMB-09", "Early Head Start"): (2, 1, "pregnancy_and_parenting_support", "EHS income test unclear (mother's income counts?)"),
 ("AMB-09", "Refugee Medical Assistance"): (0, 0, "", "refugees"),
 ("AMB-09", "Nurse-Family Partnership"): (2, 1, "pregnancy_and_parenting_support", "first-time parent; income test unclear"),
 ("AMB-09", "Benefit Navigation: Apple Health/Medicaid Renewal/Enrollment"): (2, 2, "health_coverage", ""),
 # AMB-10 Seattle, IPV, motel, 3 mo postpartum, safe housing, counseling
 ("AMB-10", "Global Solidarity Network Seattle"): (1, 1, "", "mutual aid; not a DV shelter"),
 ("AMB-10", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-10", "Harborview Primary Care at Hobson Place Clinic"): (0, 2, "", "primary care"),
 ("AMB-10", "Disaster Relief Services Offered At American Red Cross"): (0, 0, "", "disaster victims"),
 ("AMB-10", "Behavioral Health Program"): (2, 2, "emotional_support", ""),
 ("AMB-10", "El Patio Affordable Housing & ECR Transitional Housing"): (2, 1, "housing", "income rules apply; not DV-specific"),
 ("AMB-10", "Shelter Dispatch Offered At Operation Nightwatch"): (2, 1, "housing", "shelter dispatch, mostly single adults"),
 # AMB-11 Wenatchee, infant with Down syndrome, child care in January
 ("AMB-11", "Help Me Grow Washington Hotline"): (2, 2, "child_health", "refers to ESIT and CYSHCN"),
 ("AMB-11", "Chelan Douglas Child Services Association Org"): (2, 1, "childcare", "licensed centre; infant openings unknown"),
 ("AMB-11", "1300 Kittitas"): (2, 1, "childcare", "EHS/ECEAP site; income test unclear"),
 ("AMB-11", "Out-of-Network Organization"): (0, 0, "", "placeholder record"),
 ("AMB-11", "Children and Youth with Special Health Care Needs (CYSHCN)"): (2, 2, "child_health", ""),
 ("AMB-11", "Child care"): (2, 2, "childcare", ""),
 ("AMB-11", "Early Support for Infants and Toddlers Program"): (2, 2, "child_health", "Down syndrome qualifies"),
 # AMB-12 Aberdeen, in recovery, pregnant, rides, food, peer support
 ("AMB-12", "Grays Harbor CPHSS-Aberdeen"): (2, 2, "food", "WIC clinic"),
 ("AMB-12", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-12", "Paratransit Services"): (2, 2, "transportation", "Apple Health ride broker"),
 ("AMB-12", "Fixed Bus Route System Offered At Grays Harbor Transit"): (1, 2, "transportation", "she already rides the bus"),
 ("AMB-12", "Food Pantry"): (2, 2, "food", ""),
 ("AMB-12", "Parent To Parent Family Services Offered At ARC Of Grays Harbor"): (0, 0, "", "families of people with disabilities"),
 ("AMB-12", "Medical Transportation (Paratransit)"): (2, 1, "transportation", ""),
 ("AMB-12", "Peer support specialists"): (2, 2, "emotional_support", ""),
 # AMB-13 Vancouver, 9800/mo, infant care
 ("AMB-13", "Columbia Esd 112 Ece Center"): (2, 1, "childcare", "ESD-run centre; may be income-tested"),
 ("AMB-13", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-13", "Perinatal Support Washington Warm Line"): (0, 2, "", "not asked"),
 ("AMB-13", "Early Care And Education"): (2, 1, "childcare", "ESD 112; may be income-tested"),
 ("AMB-13", "Learning Avenues Child Care Centers"): (1, 0, "", "ages 2.5 to 5; she needs infant care"),
 ("AMB-13", "Y's Care Preschool Program"): (1, 0, "", "ages 2.5 to 5"),
 # AMB-14 Spokane Valley, pregnancy loss, eviction notice, money
 ("AMB-14", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-14", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", "supports pregnancy loss"),
 ("AMB-14", "Catholic Charities of Eastern Washington (CCEW) - Adult Families w/ Children"): (2, 1, "housing", ""),
 ("AMB-14", "Coaching for Suicide Bereavement"): (1, 0, "", "suicide loss"),
 ("AMB-14", "Food, Rent, and Utility Assistance"): (2, 1, "housing;money", "parish boundary rule"),
 ("AMB-14", "Spokane County Regional Veterans Services Center"): (0, 0, "", "veterans"),
 ("AMB-14", "Hospice & Palliative Care"): (2, 1, "emotional_support", "hospice grief support; open to community unclear"),
 ("AMB-14", "Financial Assistance"): (1, 1, "", "Camp Fire program"),
 # AMB-15 Olympia, student, twins, food, diapers, coverage
 ("AMB-15", "Sea Mar CHC - Tumwater Capitol Blvd SE"): (2, 2, "health_coverage", ""),
 ("AMB-15", "Sea Mar CHC-Olympia"): (2, 2, "food", "WIC clinic"),
 ("AMB-15", "Capitol Childcare Center"): (0, 2, "", "child care not asked"),
 ("AMB-15", "COVID-19: Grab 'n Go Meals"): (1, 0, "", "17 and under"),
 ("AMB-15", "Monthly Food and Supply Bank"): (2, 2, "food;baby_supplies", ""),
 ("AMB-15", "Statewide Health Insurance Benefits Assistance (SHIBA)"): (1, 1, "", "mainly Medicare counselling"),
 ("AMB-15", "Food Access"): (2, 2, "food", ""),
 # AMB-16 Toppenish, enrolled Yakama, pregnant, rides, food, Native doula
 ("AMB-16", "Yakama Nation-Toppenish"): (2, 2, "food", "Yakama Nation WIC"),
 ("AMB-16", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-16", "Toppenish CDC"): (1, 0, "", "Migrant & Seasonal Head Start: needs farmworker status; our rule says never recommend"),
 ("AMB-16", "Home Health Care"): (0, 0, "", ""),
 ("AMB-16", "Food Bank"): (2, 2, "food", ""),
 ("AMB-16", "WIC Program"): (2, 2, "food;pregnancy_and_parenting_support", "AI/AN; she is enrolled Yakama"),
 ("AMB-16", "Ride coordination"): (2, 1, "transportation", "Union Gap service area"),
 # AMB-17 Federal Way, Tagalog, postpartum, infant care 2 days, breastfeeding at work
 ("AMB-17", "Christian Faith Federal Way"): (2, 1, "childcare", "infant openings unknown"),
 ("AMB-17", "Doula Tab LLC"): (1, 1, "", "doula; out-of-state phone number"),
 ("AMB-17", "Federal Way Public Hlth Ctr"): (1, 1, "pregnancy_and_parenting_support", ""),
 ("AMB-17", "Summer day Camps Offered At Federal Way Community Center"): (0, 0, "", "ages 3-18, summer"),
 ("AMB-17", "Parenting Support Services Offered By Care Net Pregnancy & Family Services"): (1, 2, "", ""),
 ("AMB-17", "Community Activities And Classes Offered At Federal Way Community Center"): (0, 1, "", ""),
 ("AMB-17", "Maternity Support Services and Infant Case Management (MSS/ICM)"): (2, 0, "pregnancy_and_parenting_support", "MSS/ICM is for Apple Health clients; she has private insurance"),
 ("AMB-17", "Prenatal And Postnatal Care Offered At Healthpoint's Federal Way clinic"): (1, 2, "", ""),
 # AMB-18 Seattle, Mandarin, pregnant, anxiety, baby class
 ("AMB-18", "Christina Gutierrez Nd Lm Inc Ps"): (1, 2, "", "midwife; not a class"),
 ("AMB-18", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-18", "Swedish Medical Center/Ballard (Addiction Recovery Services)"): (0, 0, "", "addiction treatment"),
 ("AMB-18", "Cancer Support Services Offered At Cancer Lifeline"): (0, 0, "", "cancer"),
 ("AMB-18", "Well Women Care Offered at 3W Medical for Women"): (1, 2, "", ""),
 ("AMB-18", "Counseling and Therapy Offered at Seattle Institute for Sex Therapy"): (1, 1, "", ""),
 ("AMB-18", "Perinatal Support"): (2, 2, "emotional_support", "Perinatal Support Washington"),
 ("AMB-18", "Education And Training Offered At University Of Washington Medical Center"): (2, 2, "pregnancy_and_parenting_support", "childbirth and parenting classes"),
 ("AMB-18", "Behavioral Health Services Offered At Samaritan Center Of Puget Sound"): (2, 2, "emotional_support", ""),
 # AMB-19 Moses Lake, DACA, pregnant, uninsured, food
 ("AMB-19", "Moses Lake Community Health Center"): (2, 2, "health_coverage", ""),
 ("AMB-19", "Kids R Number 1 LLC #2"): (0, 2, "", "child care not asked"),
 ("AMB-19", "Perinatal Support Washington Warm Line"): (0, 2, "", "not asked"),
 ("AMB-19", "Maternity Support Services (MSS) - Health insurance application assistance"): (2, 2, "health_coverage", ""),
 ("AMB-19", "Food Bank"): (2, 1, "food", "income guideline; 5300/mo for 3 may be over"),
 ("AMB-19", "Health insurance application assistance"): (2, 2, "health_coverage", "same clinic, other site"),
 # AMB-20 Bremerton, military spouse, 2 mo postpartum, child care mornings, other moms
 ("AMB-20", "Marine Drive Childcare"): (2, 1, "childcare", ""),
 ("AMB-20", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-20", "Peninsula Community Health Services - Kitsap Way Dental Clinic"): (0, 2, "", "dental"),
 ("AMB-20", "Olympic Educational Service District 114 Early Learning"): (2, 1, "childcare", "ECEAP/Head Start income test"),
 ("AMB-20", "Skookum Contract Services"): (0, 0, "", "disability employment"),
 ("AMB-20", "YMCA Child Watch"): (1, 1, "childcare", "drop-in while parent is at the Y; baby under 6 months"),
 ("AMB-20", "Mama Moves Kitsap Offered At Kitsap Public Health District"): (2, 2, "emotional_support", "new-parent group"),
 ("AMB-20", "Military Family Respite Care"): (2, 2, "childcare", "military families"),
 # AMB-21 Kennewick, eviction in 14 days, shutoff notice, money
 ("AMB-21", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-21", "Benton County Department of Human Services"): (2, 1, "housing", ""),
 ("AMB-21", "Boys & Girls Club- Discovery Nursery At Legacy"): (0, 2, "", "child care not asked"),
 ("AMB-21", "Supportive Services For Veteran Families"): (0, 0, "", "veterans, Oregon"),
 ("AMB-21", "Overcome Poverty"): (1, 1, "", ""),
 ("AMB-21", "Diversion Cash Assistance (DCA)"): (2, 2, "money", "TANF-type household"),
 ("AMB-21", "Utility payment assistance - Salvation Army - Pasco Corps"): (2, 1, "utilities", ""),
 # AMB-22 Port Angeles, Deaf, ASL/text only, food, internet
 ("AMB-22", "Clallam CDHHS-Port Angeles"): (2, 2, "food", "WIC clinic; baby 9 months"),
 ("AMB-22", "Help Me Grow Washington Hotline"): (1, 2, "", "voice phone line"),
 ("AMB-22", "C&C Kids After School Enrichment Program LLC"): (0, 2, "", "child care not asked"),
 ("AMB-22", "Food And Clothing Bank Offered At The Answer For Youth"): (2, 1, "food", "youth organisation"),
 ("AMB-22", "Free or low-cost internet access"): (1, 2, "", "library on San Juan Island"),
 ("AMB-22", "Food Pantry And Commodities Offered At Salvation Army - Clallam"): (2, 2, "food", ""),
 # AMB-23 Renton, Dari, asylee, food, rides
 ("AMB-23", "PHSKC-Healthpoint-Skyway West Hill"): (2, 2, "food", "WIC clinic"),
 ("AMB-23", "Help Me Grow Washington Hotline"): (1, 2, "", ""),
 ("AMB-23", "Hopelink"): (2, 2, "transportation", "Apple Health ride broker"),
 ("AMB-23", "Food Pantry Offered At Tukwila Pantry"): (2, 1, "food", "Tukwila/SeaTac residency"),
 ("AMB-23", "Home Health Care"): (0, 0, "", ""),
 ("AMB-23", "Services"): (2, 1, "food", "Tukwila Pantry Food Bank"),
 ("AMB-23", "Food Offered At Margie Williams Helping Hands Center"): (2, 2, "food", ""),
 # AMB-24 Colville, ranch, uninsured pregnant, internet, gas money
 ("AMB-24", "NEW Health Colville Dental"): (1, 2, "health_coverage", "health centre (dental site)"),
 ("AMB-24", "Special Mobility Services"): (2, 1, "transportation", "needs Apple Health first"),
 ("AMB-24", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", ""),
 ("AMB-24", "Intensive Case Management Services"): (0, 0, "", "mental health case management"),
 ("AMB-24", "Drop-in Center"): (0, 0, "", "youth drop-in"),
 ("AMB-24", "God's Love International"): (0, 1, "", ""),
 ("AMB-24", "Project 10Million"): (2, 1, "phone_internet", "families with K-12 students on school lunch"),
 # AMB-25 Seattle, unsheltered, pregnant, fentanyl
 ("AMB-25", "Neighborcare Health at Georgetown"): (2, 2, "health_coverage", "also MOUD"),
 ("AMB-25", "Sea Mar CHC-Seattle"): (2, 2, "food", "WIC clinic"),
 ("AMB-25", "Global Solidarity Network Seattle"): (1, 1, "", ""),
 ("AMB-25", "Severe Weather Shelter Offered By Urban League Of Metropolitan Seattle"): (1, 2, "housing", "only open in severe weather"),
 ("AMB-25", "Food Pantry Offered At Providence Regina House"): (2, 1, "food", "ZIP boundary"),
 ("AMB-25", "Community Health Plan of Washington (benefits navigation)"): (2, 2, "health_coverage", ""),
 ("AMB-25", "Food Bank"): (2, 2, "food", ""),
 # AMB-26 Auburn, Marshallese (COFA), 34 wk, insulin, coverage, food, rides
 ("AMB-26", "HealthPoint Auburn"): (2, 2, "health_coverage", ""),
 ("AMB-26", "PHSKC-HealthPoint-Auburn"): (2, 2, "food", "WIC clinic"),
 ("AMB-26", "Hopelink"): (2, 1, "transportation", "needs coverage sorted first"),
 ("AMB-26", "Medication Assisted Treatment Offered By Healthpoint"): (0, 0, "", "substance use"),
 ("AMB-26", "Food Bags Offered At Messiah Lutheran Church"): (2, 2, "food", ""),
 ("AMB-26", "Preferred Communities"): (0, 0, "", "refugee resettlement"),
 ("AMB-26", "Chronic Case Management, Care Coordination & Non-Emergency Medical Transportation"): (2, 1, "transportation", ""),
}

# ---- Items that appear only in the re-runs after the gap-fill (ours_top3_pr11.json, ours_top3_v2.json), 2026-12-05.
# Same rater, same rubric. Facts from extractions.json.
J.update({
 ("AMB-04", "Energy assistance (LIHEAP) - Okanogan County Community Action Council"): (2, 2, "utilities", "electric bill; household of 6 on $3,400/month is under 150% FPL; phone scheduling"),
 ("AMB-05", "Paid Family and Medical Leave customer care"): (2, 1, "time_off_work", "self-employed: covered only if they opted in, not discussed"),
 ("AMB-06", "Global Solidarity Network Seattle"): (1, 1, "", "mutual aid in Shoreline, about 30 km from Kent; one-off help at most"),
 ("AMB-07", "Hopelink"): (1, 2, "", "Apple Health ride broker; rides were not asked for"),
 ("AMB-07", "Lifeline Support Center (phone and internet discount)"): (2, 2, "phone_internet", "on Apple Health, so Lifeline-eligible; she has no cell plan"),
 ("AMB-10", "New Beginnings Community Advocacy Program"): (2, 2, "housing;emotional_support", "DV advocacy and housing help for a survivor in a motel"),
 ("AMB-10", "THS Pregnant & Parenting Program (P3)"): (0, 0, "", "substance use treatment program; no substance use in this case"),
 ("AMB-12", "Perinatal Support Washington Warm Line"): (2, 2, "emotional_support", ""),
 ("AMB-13", "Paid Family and Medical Leave customer care"): (1, 2, "", "full-time employee, eligible; leave was not asked for"),
 ("AMB-15", "Lifeline Support Center (phone and internet discount)"): (1, 2, "", "eligible by income; not asked for"),
 ("AMB-17", "Southwest Youth & Family Services"): (1, 1, "", "family support in West Seattle, about 25 km away"),
 ("AMB-20", "THS Pregnant & Parenting Program (P3)"): (0, 0, "", "substance use treatment program, 30 km; no substance use in this case"),
 ("AMB-21", "Early Head Start"): (1, 1, "", "pregnant, so may qualify; child care was not asked for"),
 ("AMB-21", "Energy assistance (LIHEAP) - Benton-Franklin Community Action Committee"): (2, 2, "utilities", "shut-off notice; $2,100/month for 6 is far under 150% FPL"),
 ("AMB-22", "Lifeline Support Center (phone and internet discount)"): (2, 2, "phone_internet", "SSI qualifies; voice line, so she needs relay"),
 ("AMB-22", "Paratransit Services"): (1, 2, "", "ride broker; rides not asked for"),
 ("AMB-23", "Global Solidarity Network Seattle"): (1, 1, "", "mutual aid in Shoreline; halal and Dari unknown"),
 ("AMB-24", "Lifeline Support Center (phone and internet discount)"): (2, 2, "phone_internet", "household of 5 on $3,500/month is under 135% FPL; needs a carrier that serves the ranch"),
 ("AMB-25", "Southwest Youth & Family Services"): (1, 1, "", "family support; not low-barrier walk-in for an unsheltered person in active use"),
})
# ---- Items that appear after merging PR 11's fixes (SUD gating, city-centre fallback), 2026-12-05.
J.update({
 ("AMB-01", "Mary's Place Allen Family Center"): (2, 2, "baby_supplies;housing", "diapers, baby items and housing navigation for families"),
 ("AMB-05", "Black Birth"): (2, 1, "pregnancy_and_parenting_support", "doula support; focus community not discussed"),
 ("AMB-06", "St. Stephen Housing Association family housing"): (1, 0, "", "for families experiencing homelessness; she is housed"),
 ("AMB-10", "Families of Color Seattle (FOCS) parent groups"): (2, 1, "emotional_support", "peer groups for BIPOC parents; race not discussed"),
 ("AMB-18", "Gracewinds Perinatal Services, Inc."): (1, 2, "", "lactation only; she asked for emotional and pregnancy support"),
 ("AMB-20", "Families of Color Seattle (FOCS) parent groups"): (2, 1, "emotional_support", "peer groups for BIPOC parents, 27 km; race not discussed"),
 ("AMB-23", "Lifeline Support Center (phone and internet discount)"): (1, 2, "", "eligible via Apple Health; not asked for"),
})
# ---- v3: items new after PR 15 (marginal-coverage picks, veterans-only skip, language/hours data), 2026-12-05.
# Judged from the case facts and the item text only, before looking at v3 scores. Same rater, so still not blind.
YA = "Additional Access Points for Young Adults (Non-Parenting): For those between 17.5 and 24 years old and experiencing homeless in King County or are at imminent risk of being homeless"
J.update({
 ("AMB-01", YA): (1, 0, "", "coordinated entry for non-parenting young adults 17.5-24; she is 36 with 4 children"),
 ("AMB-01", "Ichs - Holly Park Medical & Dental Clinic"): (1, 2, "", "Somali-speaking staff, sliding fee; health care was not asked for"),
 ("AMB-03", "Lifeline Support Center (phone and internet discount)"): (1, 2, "", "$1,600/month for 1 is under 135% FPL; not asked for"),
 ("AMB-06", "King South Community Services Office"): (2, 1, "money", "cash help likely over TANF income for 5 on $5,000; Basic Food may apply"),
 ("AMB-07", "Help Me Grow Washington Hotline"): (1, 2, "", "referral line; she already has Apple Health"),
 ("AMB-09", "Birthroot Midwifery Service"): (2, 1, "pregnancy_and_parenting_support", "midwifery care; whether it takes her insurance is not stated"),
 ("AMB-11", "Lifeline Support Center (phone and internet discount)"): (1, 2, "", "on Apple Health; not asked for"),
 ("AMB-15", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", "can help her apply for Apple Health and WIC"),
 ("AMB-15", "Olympia Community Services Office"): (2, 1, "food", "Basic Food; student rules may limit eligibility"),
 ("AMB-16", "People for People"): (2, 2, "transportation", "Apple Health ride broker for Yakima County"),
 ("AMB-17", "ICHS at Sound Auburn"): (1, 2, "", "Tagalog-speaking staff, sliding fee; she asked for child care and pregnancy support"),
 ("AMB-18", "Families of Color Seattle (FOCS) parent groups"): (2, 2, "emotional_support", "peer parent groups for BIPOC families; Mandarin not stated"),
 ("AMB-25", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", "can help with Apple Health enrollment"),
 ("AMB-25", YA): (1, 0, "", "for young adults 17.5-24; the person is 27"),
 ("AMB-26", "Help Me Grow Washington Hotline"): (2, 2, "health_coverage", "COFA citizens qualify for Apple Health; can help apply"),
 ("AMB-26", "PHSKC-Auburn PHC-Auburn"): (2, 2, "food", "WIC; 6 people on $4,000/month is under 185% FPL"),
})

# ---- v3 after PR 15 f631438 (site-stated limits parsed): the family shelter line replaces the young-adult row.
FS = ("King County Emergency Family Shelter Intake line: Coordinates emergency shelter at multiple agencies and locations "
      "across King County for families with children as well as people who are pregnant. King county does not currently "
      "use CE for access to shelter")
J.update({
 ("AMB-01", FS): (2, 2, "housing", "pregnant, doubled up with 4 children: family shelter intake applies"),
 ("AMB-25", FS): (2, 2, "housing", "pregnant and unsheltered: shelter for pregnant people applies"),
})

# v4: after PR 18 (direct-match ranking, food banks outside Seattle). Judged from case facts and item text.
J.update({
 ("AMB-02", "Central Washington Family Medicine"): (2, 2, "health_coverage", "health centre with enrollment help and sliding fee regardless of status"),
 ("AMB-02", "Yakima Valley FWC-Lincoln Ave Yakima"): (1, 2, "", "WIC clinic; already on WIC, food not asked"),
 ("AMB-06", "ICHS at Sound Auburn"): (1, 2, "", "health centre with Vietnamese; not asked for"),
 ("AMB-08", "Benton Franklin HD-New Horizons High School"): (2, 2, "food", "WIC clinic; pregnant, on Apple Health"),
 ("AMB-11", "CVCH Orchard Middle School Health Center"): (1, 1, "", "school-based clinic; may serve students only, infant with Down syndrome needs ESIT/specialist"),
 ("AMB-14", "Spokane Trent Community Services Office"): (2, 1, "money", "cash help likely over TANF income for 4 on $3,100; Basic Food may apply"),
 ("AMB-15", "Thurston County Food Bank Olympia Pantry"): (2, 2, "food", ""),
 ("AMB-21", "Kennewick Community Services Office"): (2, 2, "money", "TANF/DCA likely: $2,100/month for 6, pregnant"),
 ("AMB-22", "Port Angeles Community Services Office"): (2, 2, "food", "Basic Food; on SSI, $1,350/month for 4"),
 ("AMB-23", "Seattle Community Fridge - Burien"): (2, 2, "food", "free community fridge, no requirements; halal unknown"),
})

# v4 re-run on PR 18 head 9142266 (school-based clinics skipped; mutual aid rent help indirect).
J.update({
 ("AMB-03", "Unify Community Health, Northeast"): (2, 2, "health_coverage", "health centre with enrollment help; uninsured and pregnant"),
 ("AMB-07", "Everett-North Clinic"): (2, 2, "health_coverage", "health centre; can check and enroll the baby's Apple Health"),
 ("AMB-08", "Tri Cities CH-Pasco"): (2, 2, "food", "WIC clinic; pregnant, on Apple Health"),
 ("AMB-11", "CVCH New Path"): (2, 2, "child_health", "freestanding health centre; paediatric care and referrals for Down syndrome"),
})

# v5: after PR 20 (head 72e5aa0; +303 records led by pregnancy/parenting support). Judged from case facts and the
# record's own eligibility notes.
J.update({
 ("AMB-02", "Castevale Center"): (2, 2, "childcare", "Head Start site; 4-year-old, under 100% FPL"),
 ("AMB-03", "Yakima Valley Farm Workers Clinic - Unify Community Health, Northeast Community Center"): (1, 1, "", "same clinic as slot 1 (its First Steps listing); MSS needs Apple Health first; not asked"),
 ("AMB-05", "Rainbow Center"): (2, 2, "emotional_support", "LGBTQ+ centre with support groups; client asked for affirming care; not perinatal-specific"),
 ("AMB-07", "De Novo Services"): (1, 2, "", "First Steps MSS/ICM provider; on Apple Health with a baby under 1; not coverage help, not asked"),
 ("AMB-09", "Sea Mar Community Health Centers – Bellingham Clinic"): (2, 1, "health_coverage;pregnancy_and_parenting_support", "health centre with enrollment help and First Steps MSS; MSS needs Apple Health, which she likely qualifies for"),
 ("AMB-09", "Brigid Collins Parenting Academy"): (2, 1, "pregnancy_and_parenting_support", "parenting programs; free baby groups start after birth"),
 ("AMB-14", "PREPARES (Catholic Charities Eastern Washington)"): (1, 0, "", "serves pregnancy to the child's 5th birthday; her pregnancy ended and her children are 8 to 15"),
 ("AMB-16", "Parent Trust Family Help Line"): (2, 2, "pregnancy_and_parenting_support", "free statewide parenting coach line"),
 ("AMB-18", "FamilyWorks Family Resource Center diaper bank"): (2, 1, "pregnancy_and_parenting_support", "family resource centre with parenting classes and playgroups; diapers from the 8th month"),
 ("AMB-19", "Community Services of Moses Lake"): (2, 2, "food", "food bank; no health coverage help"),
 ("AMB-20", "Mama Moves Kitsap"): (2, 2, "emotional_support", "nurse-led postpartum group for parents of babies"),
 ("AMB-22", "Port Angeles Food Bank"): (2, 2, "food", ""),
 ("AMB-26", "South King County Food Coalition"): (2, 1, "food", "coalition of South King food banks, 10.8 km; refers to member pantries"),
})

# v5 re-run on PR 20 head 798e2f2.
J.update({
 ("AMB-14", "The Arc of Spokane Parent to Parent"): (1, 0, "", "for parents of a child with a disability; she asked for a pregnancy loss group and none of her children has a disability on record"),
 ("AMB-23", "HealthPoint Specialty Services Clinic"): (1, 2, "", "health centre; not asked for"),
})

# v5 re-run on PR 20 head 57c0dcc.
J.update({
 ("AMB-01", "Renewal Food Bank"): (2, 2, "food;baby_supplies", "groceries and baby supplies; registration in 6 languages; 12.7 km"),
 ("AMB-05", "Open Arms Perinatal Services - Outreach doula home visiting"): (2, 1, "pregnancy_and_parenting_support", "DCYF home visiting serving Pierce; eligibility not stated, state home visiting often prioritises low income"),
 ("AMB-07", "Babies of Homelessness diaper delivery"): (1, 0, "", "for families facing homelessness; she is stably housed"),
 ("AMB-09", "Gabriel's Arts Kids LLC"): (0, 2, "", "child care not asked"),
 ("AMB-15", "Dry Tikes & Wet Wipes diaper bank"): (2, 2, "baby_supplies", "no qualifications; 4.7 km"),
 ("AMB-17", "Public Health Seattle King County - Federal Way Public Health"): (2, 0, "pregnancy_and_parenting_support", "MSS/ICM is for Apple Health clients; she has private insurance (same judgment as Unite Us's MSS/ICM item)"),
 ("AMB-18", "Open Arms Perinatal Services - Outreach doula home visiting"): (2, 1, "pregnancy_and_parenting_support", "DCYF home visiting serving King; eligibility not stated, $14,000/month may be over any income guideline"),
})

# v5 re-run on PR 20 head 16a95a1.
J.update({
 ("AMB-17", "Open Arms Perinatal Services - Outreach doula home visiting"): (2, 1, "pregnancy_and_parenting_support", "DCYF home visiting serving King; eligibility not stated"),
})

# v6: after PR 21 (head 355c1ad). Babies of Homelessness re-judged: its Need Diapers page lists King/Snohomish,
# household income at or below 30% AMI and a child in diapers, with no housing criterion (checked 2026-12-05).
# This replaces the v5 judgment, which went by the homepage's "facing homelessness" wording.
J.update({
 ("AMB-07", "Babies of Homelessness diaper delivery"): (2, 2, "baby_supplies", "Snohomish, $2,900/month for 4 is under 30% AMI, baby in diapers; no housing criterion"),
 ("AMB-13", "Baby Blues Connection peer support (Clark County)"): (1, 2, "", "free perinatal peer support; not asked for"),
 ("AMB-21", "Benton-Franklin Community Action Connections (BFCAC)"): (2, 2, "housing;utilities", "community action agency: energy and housing help; $2,100/month for 6, at risk of losing housing"),
 ("AMB-21", "TCCH Kennewick - Medical & Dental"): (1, 2, "", "health centre; uninsured and pregnant, but coverage not asked"),
})

# v7: after PR 23 (head 72f0ed2).
PSI_Q = "PSI Queer & Trans Parent Support Group (online)"
J.update({(c, PSI_Q): (1, 0, "", "online group for LGBTQIA+ parents; nothing in the case says she is LGBTQIA+")
          for c in ["AMB-04", "AMB-10", "AMB-12", "AMB-14", "AMB-20"]})
