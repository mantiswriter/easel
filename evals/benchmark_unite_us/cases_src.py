"""SYNTHETIC ambient-listening test cases for the Unite Us / findhelp benchmark.

Every transcript below is fictional, written for this evaluation. No real patients, clinicians or recordings.
Each case has:
  transcript  a short clinician-patient appointment conversation (C = clinician, P = patient, I = interpreter,
              S = support person)
  fields      intake survey v3 answers extracted from the transcript: field -> (value, quote, confirm)
              quote   exact words from the transcript that support the value (None = not discussed)
              confirm True = the clinician should confirm before it is used (inferred, sensitive or estimated)
  extra       things the transcript says that survey v3 has no field for (modality, identity needs)

build_cases.py checks that every quote is an exact substring of its transcript.
"""

CASES = [
dict(id="AMB-01", place="Seattle (Rainier Valley)", transcript="""\
C: Thanks for waiting. The interpreter is on the line. How are you feeling this week?
I: She says she is tired. The baby is moving a lot. She is 31 weeks now.
C: Your blood pressure is up again today, 142 over 92. Are you taking the medicine?
I: She says yes, but sometimes she runs out before the pharmacy refills it.
C: Okay. Who is at home with you?
I: She lives with her sister's family right now. She and her four children, ages 2, 5, 8 and 11. She says they had to leave their apartment in August because the rent went up.
C: I'm sorry. Is it okay there for now?
I: She says it is crowded, eight people in two bedrooms, and her sister says they need to find their own place soon.
C: Is food ever tight?
I: She says often the food runs out before the end of the month. The EBT is not enough with the children.
C: Is anyone working?
I: Her husband drives for a delivery app, maybe 1,800 dollars a month. Not steady.
C: You have Apple Health, right?
I: Yes. And the children too.
C: Anything you need for the baby?
I: She says diapers and a car seat. And she asks if there is help with food and a place to live. She prefers someone who speaks Somali, and a woman.
C: We can do that. Do you get to appointments okay?
I: She takes the bus. With the children it is hard but she comes.
""", fields=dict(
    language=("Somali", "She prefers someone who speaks Somali", False),
    help_wanted=("food;housing;baby_supplies", "she asks if there is help with food and a place to live", False),
    pregnancy_status=("pregnant", "She is 31 weeks now.", False),
    due_date=("2027-02-05", "She is 31 weeks now.", True),
    adults_in_household=("2", "Her husband drives for a delivery app", True),
    children_ages=("2;5;8;11", "ages 2, 5, 8 and 11", False),
    income_earned_monthly=("1800", "maybe 1,800 dollars a month", True),
    income_other_monthly=("", None, True),
    hvs_worried_food=("often", "often the food runs out before the end of the month", True),
    hvs_food_ran_out=("often", "often the food runs out before the end of the month", False),
    housing_status=("doubled_up", "She lives with her sister's family right now", False),
    transport_barrier=("no", "She takes the bus. With the children it is hard but she comes.", True),
    current_benefits=("medicaid;snap", "The EBT is not enough with the children.", True),
    insurance=("medicaid", "You have Apple Health, right?", False),
    employment=("not_working", None, True),
    risk_factors=("hypertension;high_risk_pregnancy", "Your blood pressure is up again today, 142 over 92.", True),
    first_pregnancy=("FALSE", "her four children", False),
    age=("36", None, True),
    transport=("public_transit", "She takes the bus.", False),
    safety=("women_only_staff", "and a woman", False),
    zip=("98118", None, True), county=("King", None, True),
), extra=dict(modality="in person or phone with Somali-speaking woman", identity="Somali-speaking; female staff",
               age_note="age from chart, 36")),

dict(id="AMB-02", place="Yakima", transcript="""\
C: Buenas tardes. I'll use the interpreter phone, okay? How is the baby?
I: She says the baby is good, eight weeks old, born October 9. She is breastfeeding.
C: Great. Your sugar was high in pregnancy. Have you been checking?
I: She has diabetes from before, type 2. She says she stopped the metformin because her Apple Health for pregnancy ended, she thinks, and she cannot pay.
C: Let's check on that. Who is at home?
I: Her husband and three other kids, 4, 9 and 13. Her husband works in the orchards. In winter there is less work, now maybe 2,200 a month.
C: Does the family get Basic Food or WIC?
I: The kids have WIC and Apple Health. She doesn't want to apply for things for herself because she does not have papers.
C: Thank you for telling me. That stays here. Is food enough?
I: Sometimes it is tight, sometimes they worry.
C: Is there anything you want help with?
I: She wants to know if she still has insurance. And she needs child care for the 4-year-old because she wants to go back to work packing in the spring. They have one car, the husband takes it.
""", fields=dict(
    language=("Spanish", "Buenas tardes. I'll use the interpreter phone", True),
    help_wanted=("health_coverage;childcare", "She wants to know if she still has insurance. And she needs child care", False),
    pregnancy_status=("postpartum", "eight weeks old, born October 9", False),
    birth_date=("2026-10-09", "born October 9", False),
    adults_in_household=("2", "Her husband and three other kids", False),
    children_ages=("0;4;9;13", "three other kids, 4, 9 and 13", False),
    income_earned_monthly=("2200", "now maybe 2,200 a month", True),
    hvs_worried_food=("sometimes", "Sometimes it is tight, sometimes they worry.", False),
    hvs_food_ran_out=("sometimes", "Sometimes it is tight", True),
    housing_status=("stable", None, True),
    transport_barrier=("yes", "They have one car, the husband takes it.", True),
    current_benefits=("wic;medicaid", "The kids have WIC and Apple Health.", False),
    insurance=("not_sure", "her Apple Health for pregnancy ended, she thinks", True),
    infant_insurance=("medicaid", "The kids have WIC and Apple Health.", True),
    employment=("not_working", "she wants to go back to work packing in the spring", False),
    breastfeeding=("yes", "She is breastfeeding.", False),
    first_pregnancy=("FALSE", "three other kids", False),
    risk_factors=("diabetes", "She has diabetes from before, type 2.", False),
    age=("38", None, True),
    immigration_status=("undocumented", "she does not have papers", True),
    transport=("rideshare", "They have one car, the husband takes it.", True),
    zip=("98902", None, True), county=("Yakima", None, True),
), extra=dict(modality="in person, Spanish", identity="Spanish-speaking; mixed-status family")),

dict(id="AMB-03", place="Spokane (Northeast)", transcript="""\
C: So the test was positive. How are you feeling about that?
P: Honestly kind of freaked out. I'm 24, it wasn't planned. But I think I want to keep it.
C: Okay. Your last period was around the end of September?
P: September 26th, I think.
C: That puts you at about ten weeks. Do you have insurance?
P: No. I work at a grocery store, like 25 hours a week, I'm not on their plan. I make maybe 1,600 a month.
C: Anyone else at home?
P: Just me. My boyfriend isn't really in the picture.
C: First pregnancy?
P: Yeah.
C: How did you get here today?
P: My friend drove me. I don't have a car. I missed my last appointment because the bus didn't come.
C: We can help with that. What would help most right now?
P: Insurance, for sure. And getting to appointments. I can't keep asking my friend.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("health_coverage;transportation", "Insurance, for sure. And getting to appointments.", False),
    pregnancy_status=("pregnant", "So the test was positive.", False),
    due_date=("2027-07-03", "September 26th, I think.", True),
    adults_in_household=("1", "Just me.", False),
    children_ages=("", "Just me.", False),
    income_earned_monthly=("1600", "I make maybe 1,600 a month.", True),
    income_other_monthly=("0", None, True),
    housing_status=("stable", None, True),
    transport_barrier=("yes", "I missed my last appointment because the bus didn't come.", False),
    insurance=("none", "No. I work at a grocery store", False),
    employment=("part_time", "like 25 hours a week", False),
    hours_worked_last_12mo=("1300", "like 25 hours a week", True),
    first_pregnancy=("TRUE", "Yeah.", False),
    age=("24", "I'm 24", False),
    transport=("public_transit", "the bus didn't come", False),
    zip=("99207", None, True), county=("Spokane", None, True),
), extra=dict(modality="any", identity="")),

dict(id="AMB-04", place="Omak (rural Okanogan)", transcript="""\
C: How have you been since the baby? She's five months now?
P: Five months, yeah. Born in late June. I'm... not great. I cry a lot. I don't really want to do anything.
C: Thank you for telling me. Your screening score today is 17, that's in the range where we want to get you support. Any thoughts of hurting yourself?
P: No. No, nothing like that. I just feel heavy.
C: Okay. Who's at home?
P: My husband, the baby, and our other three, they're 3, 7 and 10. He works at the mill, about 3,400 a month.
C: Is there anything stressing you on top of this?
P: The electric bill. We heat with electric and it was 380 last month. We're behind.
C: That's a lot. Have you got Apple Health?
P: The kids do. I had it for pregnancy.
C: Would you be open to talking to someone? There aren't many counselors up here.
P: I can't drive to Wenatchee every week. If someone could do it on the phone, maybe. Or video, but our internet is bad.
C: Okay, phone it is.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("emotional_support;utilities", "The electric bill.", True),
    pregnancy_status=("postpartum", "Five months, yeah. Born in late June.", False),
    birth_date=("2026-06-28", "Born in late June.", True),
    adults_in_household=("2", "My husband, the baby, and our other three", False),
    children_ages=("0;3;7;10", "they're 3, 7 and 10", False),
    income_earned_monthly=("3400", "about 3,400 a month", True),
    housing_status=("stable", None, True),
    transport_barrier=("no", None, True),
    current_benefits=("medicaid", "The kids do. I had it for pregnancy.", True),
    insurance=("medicaid", "I had it for pregnancy.", True),
    infant_insurance=("medicaid", "The kids do.", True),
    employment=("not_working", None, True),
    first_pregnancy=("FALSE", "our other three", False),
    risk_factors=("perinatal_mental_health", "Your screening score today is 17", False),
    age=("35", None, True),
    transport=("car", "I can't drive to Wenatchee every week.", True),
    zip=("98841", None, True), county=("Okanogan", None, True),
), extra=dict(modality="phone only (poor internet, long drive)", identity="")),

dict(id="AMB-05", place="Tacoma", transcript="""\
C: Hi, and welcome, both of you. Who do we have here?
P: I'm Jess, and this is my wife, Sam. Sam's my support person today.
C: Great to meet you, Sam. Jess, you're about 20 weeks?
P: Twenty weeks Tuesday. Due in late April.
C: How are things going?
P: Physically fine. Emotionally it's a lot. We had a really bad experience at our last clinic. The front desk kept asking where the father was.
C: I'm sorry. That shouldn't happen. We'll make sure your chart says what you want.
S: We want a birth class and maybe a doula where we don't have to explain ourselves.
C: Understood. How about insurance and work?
P: I'm on Sam's plan through her job at the port. We're okay money-wise, about 7,500 a month between us. Sam's leave is figured out but I'm a freelance designer.
C: Have you thought about leave for yourself?
P: That's the thing. I don't know if I can get paid leave.
C: Any history of anxiety or depression?
P: Anxiety, yeah. I've been seeing a therapist but she's not perinatal.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("pregnancy_and_parenting_support;emotional_support;time_off_work", "We want a birth class and maybe a doula", False),
    pregnancy_status=("pregnant", "you're about 20 weeks?", False),
    due_date=("2027-04-20", "Due in late April.", True),
    adults_in_household=("2", "this is my wife, Sam", False),
    children_ages=("", None, True),
    income_earned_monthly=("7500", "about 7,500 a month between us", True),
    housing_status=("stable", "We're okay money-wise", True),
    insurance=("private", "I'm on Sam's plan through her job at the port.", False),
    employment=("self_employed", "I'm a freelance designer", False),
    pfml_self_employed_opt_in=("not_sure", "I don't know if I can get paid leave.", True),
    first_pregnancy=("TRUE", None, True),
    risk_factors=("perinatal_mental_health", "Anxiety, yeah.", False),
    age=("29", None, True),
    lgbtq_affirming=("required", "where we don't have to explain ourselves", False),
    transport=("car", None, True),
    zip=("98405", None, True), county=("Pierce", None, True),
), extra=dict(modality="in person class; telehealth therapy OK", identity="LGBTQ+ couple; affirming providers required")),

dict(id="AMB-06", place="Kent", transcript="""\
C: Chào chị. The interpreter is here. How's the sugar log?
I: She says the numbers after dinner are high, 160, 170. She is trying the diet.
C: We'll start insulin at night. Because you're 40 and with the diabetes, we'll do more ultrasounds. You're 27 weeks.
I: She says okay. She worries about the nail salon. She owns it with her husband. If she has many appointments, who works?
C: Is the salon your only income?
I: Yes, about 5,000 a month for the family after the costs. She has three kids, 6, 12 and 15.
C: Do you have insurance?
I: They bought a plan from the exchange. It is expensive.
C: After the baby, will you be able to take time off?
I: She says she does not know. She never signed up for anything like that, she is self-employed.
C: What help would be good?
I: Time off after the baby, and money if she cannot work. She prefers Vietnamese.
""", fields=dict(
    language=("Vietnamese", "She prefers Vietnamese.", False),
    help_wanted=("time_off_work;money", "Time off after the baby, and money if she cannot work.", False),
    pregnancy_status=("pregnant", "You're 27 weeks.", False),
    due_date=("2027-03-01", "You're 27 weeks.", True),
    adults_in_household=("2", "She owns it with her husband.", False),
    children_ages=("6;12;15", "She has three kids, 6, 12 and 15.", False),
    income_earned_monthly=("5000", "about 5,000 a month for the family after the costs", True),
    housing_status=("stable", None, True),
    insurance=("private", "They bought a plan from the exchange.", False),
    employment=("self_employed", "she is self-employed", False),
    pfml_self_employed_opt_in=("no", "She never signed up for anything like that", False),
    first_pregnancy=("FALSE", "She has three kids", False),
    risk_factors=("gestational_diabetes;high_risk_pregnancy", "Because you're 40 and with the diabetes", False),
    age=("40", "Because you're 40", False),
    transport=("car", None, True),
    zip=("98032", None, True), county=("King", None, True),
), extra=dict(modality="in person or phone, Vietnamese", identity="Vietnamese-speaking small-business owner")),

dict(id="AMB-07", place="Everett", transcript="""\
C: Dobryi den. Is Ukrainian okay with the interpreter?
I: Yes, she says Ukrainian or Russian is fine.
C: Your baby is three weeks old. How is feeding?
I: She is breastfeeding, it hurts sometimes. She asks if there is a lactation person.
C: We have one. Who is at home with you?
I: She lives with her husband and their daughter, she is 6. They came in 2023 with U4U, parole.
C: Is your husband working?
I: He works at a warehouse, 2,900 a month.
C: Do you and the baby have insurance?
I: She had Apple Health for the pregnancy. She does not know if the baby is enrolled. And their phone plan was cut, she uses Wi-Fi only.
C: Okay. We should check the baby's coverage today. What else?
I: Diapers are very expensive. She asks for diapers and help with the phone.
""", fields=dict(
    language=("Russian", "she says Ukrainian or Russian is fine", True),
    help_wanted=("baby_supplies;phone_internet;health_coverage", "She asks for diapers and help with the phone.", False),
    pregnancy_status=("postpartum", "Your baby is three weeks old.", False),
    birth_date=("2026-11-13", "Your baby is three weeks old.", True),
    adults_in_household=("2", "her husband and their daughter", False),
    children_ages=("0;6", "she is 6", False),
    income_earned_monthly=("2900", "He works at a warehouse, 2,900 a month.", False),
    housing_status=("stable", None, True),
    current_benefits=("medicaid", "She had Apple Health for the pregnancy.", True),
    insurance=("medicaid", "She had Apple Health for the pregnancy.", False),
    infant_insurance=("not_sure", "She does not know if the baby is enrolled.", False),
    employment=("not_working", None, True),
    breastfeeding=("yes", "She is breastfeeding", False),
    first_pregnancy=("FALSE", "their daughter, she is 6", False),
    age=("31", None, True),
    immigration_status=("other_lawfully_present", "They came in 2023 with U4U, parole.", True),
    transport=("public_transit", None, True),
    zip=("98201", None, True), county=("Snohomish", None, True),
), extra=dict(modality="Wi-Fi only; no cell plan, so callbacks are hard", identity="Ukrainian/Russian-speaking; humanitarian parolee")),

dict(id="AMB-08", place="Pasco", transcript="""\
C: Señora, how is the breathing today?
I: She says the asthma is worse with the dust from the fields. She uses the inhaler two or three times a day.
C: And your blood pressure is 138 over 88. You're 22 weeks, and you're 41, so we're watching closely.
I: She says yes, this is her sixth baby. The kids are 3, 6, 9, 12 and 16.
C: How is the family doing with food?
I: They get Basic Food. She says it often runs out in the third week.
C: Work?
I: Her husband works at the potato plant, 3,100 a month. She stays home with the little ones.
C: How did you get here today?
I: Her oldest drove her, but he has school. Sometimes she has no ride.
C: What would help?
I: Food, and child care for the 3-year-old so she can rest. And rides to the doctor.
""", fields=dict(
    language=("Spanish", "Señora", True),
    help_wanted=("food;childcare;transportation", "Food, and child care for the 3-year-old so she can rest. And rides to the doctor.", False),
    pregnancy_status=("pregnant", "You're 22 weeks", False),
    due_date=("2027-04-06", "You're 22 weeks", True),
    adults_in_household=("2", "Her husband works at the potato plant", True),
    children_ages=("3;6;9;12;16", "The kids are 3, 6, 9, 12 and 16.", False),
    income_earned_monthly=("3100", "3,100 a month", False),
    hvs_worried_food=("often", "it often runs out in the third week", True),
    hvs_food_ran_out=("often", "it often runs out in the third week", False),
    housing_status=("stable", None, True),
    transport_barrier=("yes", "Sometimes she has no ride.", False),
    current_benefits=("snap;medicaid", "They get Basic Food.", True),
    insurance=("medicaid", None, True),
    employment=("not_working", "She stays home with the little ones.", False),
    first_pregnancy=("FALSE", "this is her sixth baby", False),
    risk_factors=("asthma;hypertension;high_risk_pregnancy", "the asthma is worse", False),
    age=("41", "you're 41", False),
    transport=("rideshare", "Her oldest drove her", True),
    zip=("99301", None, True), county=("Franklin", None, True),
), extra=dict(modality="in person, Spanish", identity="Spanish-speaking farmworker family")),

dict(id="AMB-09", place="Bellingham", transcript="""\
C: Hi Kayla. Is it okay if your mom stays for this part?
P: Yeah, it's fine.
C: You're 19, and about 14 weeks along. How are you feeling?
P: Sick in the mornings. Kind of scared. I don't know anything about babies.
C: That's normal. Are you living at home?
P: Yeah, with my mom and my little brother, he's 12. My mom works at the hospital.
S: I make about 4,200 a month. Kayla's on my insurance until she's 26.
C: Are you working or in school, Kayla?
P: I'm doing community college part-time. No job right now.
C: Would it help to have a nurse visit you at home, someone who helps first-time moms through the whole thing?
P: That would be really nice actually.
C: Anything else?
P: Maybe a class? And I want to know if I can get my own insurance, so my mom doesn't see everything.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("pregnancy_and_parenting_support;health_coverage", "That would be really nice actually.", True),
    pregnancy_status=("pregnant", "about 14 weeks along", False),
    due_date=("2027-06-06", "about 14 weeks along", True),
    adults_in_household=("2", "with my mom and my little brother", False),
    children_ages=("12", "he's 12", False),
    income_earned_monthly=("4200", "I make about 4,200 a month.", False),
    housing_status=("stable", "Yeah, with my mom", False),
    insurance=("private", "Kayla's on my insurance until she's 26.", False),
    employment=("student", "I'm doing community college part-time.", False),
    first_pregnancy=("TRUE", "I don't know anything about babies.", True),
    risk_factors=("", None, True),
    age=("19", "You're 19", False),
    minor_lives_with_parents=("", None, False),
    transport=("car", None, True),
    zip=("98225", None, True), county=("Whatcom", None, True),
), extra=dict(modality="home visits welcome", identity="young first-time parent; wants confidentiality from parent")),

dict(id="AMB-10", place="Seattle (Central District)", transcript="""\
C: Before we start, is it safe to talk right now?
P: Yeah. He doesn't know where I am. We're at a motel on Aurora, me and the kids.
C: I'm glad you're here. Your baby is about three months?
P: Three months on the 10th. Born September 10th. And my son is 4.
C: Are you hurt anywhere?
P: Not now. It was bad in October. That's when I left.
C: Thank you for trusting me. How are you paying for the motel?
P: My last check from the job, but that's almost gone. I was working at a daycare, about 2,000 a month, but I stopped when I left.
C: Do you have Apple Health?
P: Yes, me and both kids.
C: What do you need most?
P: Somewhere safe to stay that he can't find. And I don't sleep, I keep thinking about it. I need to talk to someone.
C: We'll keep your address out of anything we send.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("housing;emotional_support", "Somewhere safe to stay that he can't find.", False),
    pregnancy_status=("postpartum", "Born September 10th.", False),
    birth_date=("2026-09-10", "Born September 10th.", False),
    adults_in_household=("1", "me and the kids", False),
    children_ages=("0;4", "And my son is 4.", False),
    income_earned_monthly=("0", "I stopped when I left", True),
    income_other_monthly=("0", None, True),
    housing_status=("hotel_motel", "We're at a motel on Aurora", False),
    current_benefits=("medicaid", "Yes, me and both kids.", False),
    insurance=("medicaid", "Yes, me and both kids.", False),
    infant_insurance=("medicaid", "Yes, me and both kids.", False),
    employment=("not_working", "I stopped when I left", False),
    first_pregnancy=("FALSE", "my son is 4", False),
    risk_factors=("intimate_partner_violence;perinatal_mental_health", "It was bad in October. That's when I left.", True),
    age=("33", None, True),
    safety=("confidential_address", "We'll keep your address out of anything we send.", False),
    transport=("public_transit", None, True),
    zip=("98144", None, True), county=("King", None, True),
), extra=dict(modality="phone or in person; must not be traceable", identity="IPV survivor; confidential address")),

dict(id="AMB-11", place="Wenatchee", transcript="""\
C: Hola. How is little Mateo doing?
I: She says he is six months, born in June. He has Down syndrome and the heart doctor in Seattle wants to see him again.
C: That's a long trip. How do you get there?
I: Her husband drives but loses a day of work. They also have three girls, 5, 8 and 14.
C: And how are you? Your A1c was 8.1.
I: She says she forgets the pills. She is tired, she does not sleep with the baby.
C: Is the family on Apple Health?
I: The baby and the kids yes. She has insurance from her job but she is on leave.
C: How is money?
I: Her husband makes 3,800, she was making 2,400 at the clinic before. Now nothing.
C: What would help?
I: Someone who helps with Mateo's appointments and therapies. And child care when she goes back in January.
""", fields=dict(
    language=("Spanish", "Hola.", True),
    help_wanted=("child_health;childcare", "Someone who helps with Mateo's appointments and therapies.", False),
    pregnancy_status=("postpartum", "he is six months, born in June", False),
    birth_date=("2026-06-04", "born in June", True),
    adults_in_household=("2", "Her husband drives", False),
    children_ages=("0;5;8;14", "three girls, 5, 8 and 14", False),
    income_earned_monthly=("3800", "Her husband makes 3,800", False),
    housing_status=("stable", None, True),
    current_benefits=("medicaid", "The baby and the kids yes.", False),
    insurance=("private", "She has insurance from her job", False),
    infant_insurance=("medicaid", "The baby and the kids yes.", False),
    employment=("full_time", "she was making 2,400 at the clinic before", True),
    hours_worked_last_12mo=("1500", None, True),
    child_special_health_needs=("yes", "He has Down syndrome", False),
    first_pregnancy=("FALSE", "three girls", False),
    risk_factors=("diabetes", "Your A1c was 8.1.", False),
    age=("37", None, True),
    transport=("car", "Her husband drives", False),
    zip=("98801", None, True), county=("Chelan", None, True),
), extra=dict(modality="in person or phone, Spanish", identity="Spanish-speaking; child with complex medical needs")),

dict(id="AMB-12", place="Aberdeen (Grays Harbor)", transcript="""\
C: How's the Suboxone going?
P: Good. Eleven months clean. I'm not going back.
C: That's huge. You're 18 weeks now. How are the boys?
P: They're 7 and 9, they're with me. Their dad's gone.
C: Who else is at home?
P: Just us three. I rent a room in a house.
C: Do you have enough food?
P: Sometimes it runs out. I get Basic Food, 600, it doesn't last.
C: Work?
P: I clean houses, cash, maybe 900 a month.
C: How did you get here today?
P: Walked to the bus, two buses. My car got repo'd. I almost didn't make it.
C: What can we help with?
P: A ride to these appointments. Food. And honestly someone to talk to who gets it, a mom in recovery or something.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("transportation;food;emotional_support", "A ride to these appointments. Food.", False),
    pregnancy_status=("pregnant", "You're 18 weeks now.", False),
    due_date=("2027-05-07", "You're 18 weeks now.", True),
    adults_in_household=("1", "Just us three.", False),
    children_ages=("7;9", "They're 7 and 9", False),
    income_earned_monthly=("900", "maybe 900 a month", True),
    income_other_monthly=("0", None, True),
    hvs_worried_food=("sometimes", "Sometimes it runs out.", True),
    hvs_food_ran_out=("sometimes", "Sometimes it runs out.", False),
    housing_status=("stable", "I rent a room in a house.", True),
    transport_barrier=("yes", "I almost didn't make it.", False),
    current_benefits=("snap;medicaid", "I get Basic Food, 600", True),
    insurance=("medicaid", None, True),
    employment=("self_employed", "I clean houses, cash", False),
    first_pregnancy=("FALSE", "They're 7 and 9", False),
    risk_factors=("substance_use", "How's the Suboxone going?", False),
    age=("34", None, True),
    transport=("public_transit", "Walked to the bus, two buses.", False),
    zip=("98520", None, True), county=("Grays Harbor", None, True),
), extra=dict(modality="in person or phone; peer support in recovery", identity="parent in recovery (MOUD)")),

dict(id="AMB-13", place="Vancouver", transcript="""\
C: Six weeks postpartum, how are you healing?
P: Good. Back to almost normal. Just tired.
C: You mentioned work stress last time.
P: Yeah. I'm a full-time accountant, I've been there four years. I'm on paid leave now through the state, it ends in January.
C: Good. Who's at home?
P: My husband and the baby. Just the three of us. We make about 9,800 together.
C: And after leave?
P: That's my question. We can't find infant care anywhere. Every center has a waitlist until next fall.
C: Anything else?
P: No, we're okay otherwise. Just the child care.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("childcare", "Just the child care.", False),
    pregnancy_status=("postpartum", "Six weeks postpartum", False),
    birth_date=("2026-10-23", "Six weeks postpartum", True),
    adults_in_household=("2", "My husband and the baby.", False),
    children_ages=("0", "Just the three of us.", False),
    income_earned_monthly=("9800", "We make about 9,800 together.", True),
    housing_status=("stable", "we're okay otherwise", True),
    insurance=("private", None, True),
    infant_insurance=("private", None, True),
    employment=("full_time", "I'm a full-time accountant", False),
    hours_worked_last_12mo=("2080", "I've been there four years", True),
    current_benefits=("", None, True),
    first_pregnancy=("TRUE", "Just the three of us.", True),
    age=("28", None, True),
    transport=("car", None, True),
    zip=("98661", None, True), county=("Clark", None, True),
), extra=dict(modality="any", identity="")),

dict(id="AMB-14", place="Spokane Valley", transcript="""\
C: I'm so sorry about the miscarriage. How are you doing?
P: Not good. It was at 11 weeks, October 1st. Everyone acts like I should be over it.
C: There's no timeline. How's your blood pressure been?
P: It's up. 150 something at home. I'm back on lisinopril.
C: Okay. Who's at home with you?
P: My three, they're 8, 10 and 15. Their dad pays some support, 500. I work at a call center, 2,600.
C: Is money tight?
P: Since I took time off, yeah. I'm behind on rent, they gave me a notice.
C: What would help?
P: Talking to someone. Maybe a group for, you know, loss. And help with the rent before we get kicked out.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("emotional_support;housing;money", "Talking to someone. Maybe a group for, you know, loss.", False),
    pregnancy_status=("pregnancy_ended_no_birth", "It was at 11 weeks, October 1st.", False),
    pregnancy_end_date=("2026-10-01", "October 1st", False),
    adults_in_household=("1", "My three", True),
    children_ages=("8;10;15", "they're 8, 10 and 15", False),
    income_earned_monthly=("2600", "I work at a call center, 2,600.", False),
    income_other_monthly=("500", "Their dad pays some support, 500.", False),
    housing_status=("at_risk", "I'm behind on rent, they gave me a notice.", False),
    insurance=("private", None, True),
    employment=("full_time", "I work at a call center", True),
    hours_worked_last_12mo=("1900", None, True),
    first_pregnancy=("FALSE", "My three", False),
    risk_factors=("hypertension;perinatal_mental_health", "I'm back on lisinopril.", False),
    age=("39", None, True),
    transport=("car", None, True),
    zip=("99216", None, True), county=("Spokane", None, True),
), extra=dict(modality="group or phone", identity="pregnancy loss")),

dict(id="AMB-15", place="Olympia", transcript="""\
C: So, two heartbeats. Twins!
P: Oh my god. Okay. Okay.
C: You're 12 weeks. How are you doing otherwise?
P: I'm a full-time student at Evergreen. I live with my partner, he works at a coffee shop, like 1,900 a month. I get a little from financial aid but that goes to tuition.
C: Are you on any benefits?
P: No. I have the student health plan.
C: Food okay?
P: We skip meals sometimes at the end of the month. Sometimes we worry about it.
C: With twins you'll want to plan ahead.
P: I'm going to need two of everything. Diapers, food, everything. And will my insurance even cover twins?
""", fields=dict(
    language=("English", None, False),
    help_wanted=("food;baby_supplies;health_coverage", "Diapers, food, everything.", False),
    pregnancy_status=("pregnant", "You're 12 weeks.", False),
    due_date=("2027-06-18", "You're 12 weeks.", True),
    expected_babies=("2", "So, two heartbeats. Twins!", False),
    adults_in_household=("2", "I live with my partner", False),
    children_ages=("", None, True),
    income_earned_monthly=("1900", "like 1,900 a month", True),
    income_other_monthly=("0", "that goes to tuition", True),
    hvs_worried_food=("sometimes", "Sometimes we worry about it.", False),
    hvs_food_ran_out=("sometimes", "We skip meals sometimes at the end of the month.", False),
    housing_status=("stable", None, True),
    insurance=("other", "I have the student health plan.", False),
    employment=("student", "I'm a full-time student", False),
    current_benefits=("", "No.", False),
    first_pregnancy=("TRUE", None, True),
    age=("23", None, True),
    transport=("public_transit", None, True),
    zip=("98501", None, True), county=("Thurston", None, True),
), extra=dict(modality="any", identity="student")),

dict(id="AMB-16", place="Toppenish (Yakama Nation area)", transcript="""\
C: Good to see you again. You're 25 weeks. How's the sugar?
P: Not great. I've had diabetes since my last pregnancy, it never went away.
C: We'll adjust the insulin. Do you see anyone at the IHS clinic too?
P: Sometimes, for the kids. I'm enrolled Yakama.
C: How are things at home?
P: Me, my mom, and my three, 4, 8 and 11. My mom gets SSI. I work at the casino, 30 hours, like 2,300 a month.
C: Getting here okay?
P: It's 20 miles. My car's been broken two months. My cousin drives me when she can.
C: Food?
P: Sometimes it runs out before the end of the month.
C: What would help?
P: Rides, for sure. Food. And I'd like a Native doula or someone from the community.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("transportation;food;pregnancy_and_parenting_support", "Rides, for sure. Food.", False),
    pregnancy_status=("pregnant", "You're 25 weeks.", False),
    due_date=("2027-03-19", "You're 25 weeks.", True),
    adults_in_household=("2", "Me, my mom, and my three", False),
    children_ages=("4;8;11", "4, 8 and 11", False),
    income_earned_monthly=("2300", "like 2,300 a month", True),
    income_other_monthly=("", "My mom gets SSI.", True),
    hvs_worried_food=("sometimes", "Sometimes it runs out", True),
    hvs_food_ran_out=("sometimes", "Sometimes it runs out before the end of the month.", False),
    housing_status=("stable", None, True),
    transport_barrier=("yes", "My car's been broken two months.", False),
    current_benefits=("ssi", "My mom gets SSI.", False),
    insurance=("medicaid", None, True),
    employment=("part_time", "I work at the casino, 30 hours", False),
    hours_worked_last_12mo=("1560", "30 hours", True),
    first_pregnancy=("FALSE", "my three", False),
    risk_factors=("diabetes;high_risk_pregnancy", "I've had diabetes since my last pregnancy", False),
    age=("35", None, True),
    transport=("rideshare", "My cousin drives me when she can.", True),
    zip=("98948", None, True), county=("Yakima", None, True),
), extra=dict(modality="in person, rural; 20 miles from clinic", identity="enrolled Yakama member; wants Native doula / community-based")),

dict(id="AMB-17", place="Federal Way", transcript="""\
C: Kumusta! How's the baby?
P: She's good, two months. Born October 1st. I'm going back to work at the nursing home next week.
C: Are you still breastfeeding?
P: Yes, I want to keep going but I don't know how with my shifts. Twelve hours.
C: Who will watch the baby?
P: My mother-in-law, but only three days. My other kids are 7 and 10, they're in school.
C: How's money?
P: My husband and I make about 6,000 together. We have insurance through my job.
C: Anything you need?
P: Help with breastfeeding at work, a pump maybe. And child care for the other days. I'm more comfortable in Tagalog if there's someone.
""", fields=dict(
    language=("Tagalog", "I'm more comfortable in Tagalog", False),
    help_wanted=("childcare;pregnancy_and_parenting_support", "Help with breastfeeding at work, a pump maybe. And child care for the other days.", False),
    pregnancy_status=("postpartum", "Born October 1st.", False),
    birth_date=("2026-10-01", "Born October 1st.", False),
    adults_in_household=("3", "My mother-in-law", True),
    children_ages=("0;7;10", "My other kids are 7 and 10", False),
    income_earned_monthly=("6000", "about 6,000 together", True),
    housing_status=("stable", None, True),
    insurance=("private", "We have insurance through my job.", False),
    infant_insurance=("private", "We have insurance through my job.", True),
    employment=("full_time", "Twelve hours.", True),
    hours_worked_last_12mo=("1800", None, True),
    breastfeeding=("yes", "Yes, I want to keep going", False),
    first_pregnancy=("FALSE", "My other kids are 7 and 10", False),
    age=("36", None, True),
    transport=("car", None, True),
    zip=("98003", None, True), county=("King", None, True),
), extra=dict(modality="any; shift worker needs evening/weekend hours", identity="Tagalog preferred")),

dict(id="AMB-18", place="Seattle (Wallingford)", transcript="""\
C: The interpreter is joining. Ni hao.
I: She says she prefers Mandarin. She is 16 weeks.
C: How are you feeling?
I: She says very anxious. She has panic at night. Her husband works long hours at a tech company, and they have no family here.
C: Did you have anxiety before?
I: Yes, in China she saw a doctor. Here she does not know where to go.
C: Is your insurance through his work?
I: Yes. They are on visas, his work visa. Money is fine.
C: Is this your first baby?
I: Yes. She wants to learn how to care for a baby, a class in Chinese if possible. And someone to talk to.
""", fields=dict(
    language=("Chinese", "she prefers Mandarin", False),
    help_wanted=("emotional_support;pregnancy_and_parenting_support", "And someone to talk to.", False),
    pregnancy_status=("pregnant", "She is 16 weeks.", False),
    due_date=("2027-05-21", "She is 16 weeks.", True),
    adults_in_household=("2", "Her husband works long hours", False),
    children_ages=("", "Is this your first baby?", True),
    income_earned_monthly=("14000", "Money is fine.", True),
    housing_status=("stable", None, True),
    insurance=("private", "Yes.", True),
    employment=("not_working", None, True),
    first_pregnancy=("TRUE", "Yes. She wants to learn how to care for a baby", False),
    risk_factors=("perinatal_mental_health", "She has panic at night.", False),
    age=("38", None, True),
    immigration_status=("other_lawfully_present", "They are on visas, his work visa.", True),
    transport=("public_transit", None, True),
    zip=("98103", None, True), county=("King", None, True),
), extra=dict(modality="Mandarin-speaking; telehealth fine", identity="Mandarin-speaking; isolated newcomer")),

dict(id="AMB-19", place="Moses Lake", transcript="""\
C: Hi Daniela. You're about 9 weeks. Congratulations.
P: Thanks. I'm a little worried about the cost. I don't have insurance.
C: Are you working?
P: At a dairy, full-time, 40 hours. About 2,800. My boyfriend lives with me, he's 2,500.
C: Is it okay if I ask about status? It only matters for some programs.
P: I have DACA.
C: Thank you. Any other kids?
P: No, first one.
C: Food okay?
P: Sometimes we worry about it. Rent is a lot.
C: What can we help with?
P: Insurance first. And food if there's something.
""", fields=dict(
    language=("English", None, True),
    help_wanted=("health_coverage;food", "Insurance first. And food if there's something.", False),
    pregnancy_status=("pregnant", "You're about 9 weeks.", False),
    due_date=("2027-07-09", "You're about 9 weeks.", True),
    adults_in_household=("2", "My boyfriend lives with me", False),
    children_ages=("", "No, first one.", False),
    income_earned_monthly=("5300", "About 2,800. My boyfriend lives with me, he's 2,500.", True),
    hvs_worried_food=("sometimes", "Sometimes we worry about it.", False),
    hvs_food_ran_out=("never", None, True),
    housing_status=("stable", "Rent is a lot.", True),
    insurance=("none", "I don't have insurance.", False),
    employment=("full_time", "full-time, 40 hours", False),
    hours_worked_last_12mo=("2080", "40 hours", True),
    first_pregnancy=("TRUE", "No, first one.", False),
    age=("26", None, True),
    immigration_status=("daca", "I have DACA.", False),
    transport=("car", None, True),
    zip=("98837", None, True), county=("Grant", None, True),
), extra=dict(modality="any; bilingual", identity="DACA recipient")),

dict(id="AMB-20", place="Bremerton", transcript="""\
C: How's everything at home with the new baby?
P: Hard. My husband deployed three weeks after she was born. She's two months. I'm alone with her and my son, he's 2.
C: That's a lot. How's your mood?
P: I'm okay most days. Some days I don't get out of bed. My mom's in Texas.
C: Your score today is 12. Have you connected with anyone on base?
P: Not really. I don't know anyone yet. We just moved from San Diego.
C: Insurance?
P: Tricare. Money's fine, his pay is about 4,600.
C: What would help most?
P: Child care for a couple of mornings so I can sleep. And maybe other moms to talk to.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("childcare;emotional_support", "Child care for a couple of mornings so I can sleep.", False),
    pregnancy_status=("postpartum", "She's two months.", False),
    birth_date=("2026-10-04", "She's two months.", True),
    adults_in_household=("1", "I'm alone with her and my son", True),
    children_ages=("0;2", "he's 2", False),
    income_earned_monthly=("4600", "his pay is about 4,600", True),
    housing_status=("stable", None, True),
    insurance=("other", "Tricare.", False),
    infant_insurance=("private", "Tricare.", True),
    employment=("not_working", None, True),
    first_pregnancy=("FALSE", "my son, he's 2", False),
    risk_factors=("perinatal_mental_health", "Your score today is 12.", False),
    age=("22", None, True),
    transport=("car", None, True),
    zip=("98312", None, True), county=("Kitsap", None, True),
), extra=dict(modality="in person groups or phone", identity="military spouse, new to area")),

dict(id="AMB-21", place="Kennewick", transcript="""\
C: Your blood pressure's 146 over 94 today. You're 30 weeks. We'll need you twice a week now.
P: Twice a week? I can't. I'm already behind on rent and the power bill.
C: Tell me what's going on.
P: My husband got laid off from the refinery in September. He's on unemployment, like 2,100. I don't work, I have four kids, 5, 7, 12 and 14.
C: Are you on Apple Health?
P: We just applied. And Basic Food. Haven't heard back.
C: Okay. And housing?
P: Landlord gave us 14 days. The power company sent a shutoff notice.
C: We'll get you connected today. What's most urgent?
P: Not losing the house. The power. And money for the bills.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("housing;utilities;money", "Not losing the house. The power. And money for the bills.", False),
    pregnancy_status=("pregnant", "You're 30 weeks.", False),
    due_date=("2027-02-12", "You're 30 weeks.", True),
    adults_in_household=("2", "My husband got laid off", False),
    children_ages=("5;7;12;14", "four kids, 5, 7, 12 and 14", False),
    income_earned_monthly=("0", "My husband got laid off from the refinery in September.", True),
    income_other_monthly=("2100", "He's on unemployment, like 2,100.", False),
    housing_status=("at_risk", "Landlord gave us 14 days.", False),
    current_benefits=("", "We just applied.", True),
    insurance=("none", "We just applied.", True),
    employment=("not_working", "I don't work", False),
    first_pregnancy=("FALSE", "I have four kids", False),
    risk_factors=("hypertension;high_risk_pregnancy", "Your blood pressure's 146 over 94 today.", False),
    age=("41", None, True),
    transport=("car", None, True),
    zip=("99336", None, True), county=("Benton", None, True),
), extra=dict(modality="any; urgent (eviction notice, shutoff)", identity="")),

dict(id="AMB-22", place="Port Angeles", transcript="""\
C: (typed on screen, with ASL interpreter on video) Hi Rachel. How is the baby?
P: (signed, voiced by interpreter) He's 9 months. Born March 2nd. Busy, crawling everywhere.
C: Great. And you? Any concerns?
P: Money for food. We use the food bank but the hours are bad for me, and I can't call them, they don't answer texts.
C: Who's at home?
P: Me, the baby, and my twins, they're 6. Their dad helps a bit, 400 a month. I get SSI, 950.
C: Do you have a phone?
P: My video phone stopped working, the internet got shut off. I need internet for VRS. That's how I call anyone.
C: Okay. What should we work on?
P: Food and internet. Anywhere I go needs to text or have an ASL interpreter.
""", fields=dict(
    language=("English", "with ASL interpreter on video", True),
    help_wanted=("food;phone_internet", "Food and internet.", False),
    pregnancy_status=("postpartum", "He's 9 months. Born March 2nd.", False),
    birth_date=("2026-03-02", "Born March 2nd.", False),
    adults_in_household=("1", "Me, the baby, and my twins", False),
    children_ages=("0;6;6", "my twins, they're 6", False),
    income_earned_monthly=("0", None, True),
    income_other_monthly=("1350", "Their dad helps a bit, 400 a month. I get SSI, 950.", False),
    hvs_worried_food=("often", "Money for food.", True),
    hvs_food_ran_out=("sometimes", "We use the food bank", True),
    housing_status=("stable", None, True),
    current_benefits=("ssi;medicaid", "I get SSI, 950.", False),
    insurance=("medicaid", None, True),
    employment=("not_working", None, True),
    first_pregnancy=("FALSE", "my twins", False),
    age=("34", None, True),
    transport=("car", None, True),
    zip=("98362", None, True), county=("Clallam", None, True),
), extra=dict(modality="text or ASL only; no voice phone", identity="Deaf, ASL user")),

dict(id="AMB-23", place="Renton", transcript="""\
C: Salaam. The Dari interpreter is here.
I: She says thank you. She is 20 weeks pregnant.
C: You arrived last year?
I: Yes, from Afghanistan, they have asylum now. She, her husband, and four children, 3, 6, 9 and 10.
C: How are you managing?
I: Her husband works at the airport, cleaning, about 2,600. Rent is 2,100. Food is often not enough.
C: Do you have Apple Health?
I: Yes, all of them. And Basic Food, but it was cut when he started work.
C: How do you get to appointments?
I: The bus, with two transfers. Sometimes she misses because the kids are sick.
C: What help would be good?
I: Food. Rides to the doctor. She asks if there is a Muslim or Afghan women's group, and halal food.
""", fields=dict(
    language=("Other", "The Dari interpreter is here.", False),
    help_wanted=("food;transportation", "Food. Rides to the doctor.", False),
    pregnancy_status=("pregnant", "She is 20 weeks pregnant.", False),
    due_date=("2027-04-23", "She is 20 weeks pregnant.", True),
    adults_in_household=("2", "She, her husband, and four children", False),
    children_ages=("3;6;9;10", "four children, 3, 6, 9 and 10", False),
    income_earned_monthly=("2600", "about 2,600", True),
    hvs_worried_food=("often", "Food is often not enough.", False),
    hvs_food_ran_out=("often", "Food is often not enough.", False),
    housing_status=("stable", "Rent is 2,100.", True),
    transport_barrier=("yes", "Sometimes she misses", False),
    current_benefits=("medicaid;snap", "Yes, all of them. And Basic Food", True),
    insurance=("medicaid", "Yes, all of them.", False),
    employment=("not_working", None, True),
    first_pregnancy=("FALSE", "four children", False),
    age=("32", None, True),
    immigration_status=("refugee_asylee", "they have asylum now", False),
    religion=("muslim", "She asks if there is a Muslim or Afghan women's group", False),
    diet=("halal", "and halal food", False),
    transport=("public_transit", "The bus, with two transfers.", False),
    zip=("98057", None, True), county=("King", None, True),
), extra=dict(modality="Dari interpreter; in person", identity="Afghan asylee; Muslim; halal")),

dict(id="AMB-24", place="Colville (rural Stevens County)", transcript="""\
C: You drove an hour to get here?
P: Hour and ten. We're out past Addy. No cell service at the house.
C: You're 15 weeks. How are you feeling?
P: Okay. Tired. I've got three already, 2, 5 and 8, and we run cattle, so there's no break.
C: Do you have insurance?
P: No. We let it go, it was 1,400 a month for the family. The ranch makes maybe 3,500 a month in a good month, some months nothing.
C: You may qualify for Apple Health with a pregnancy. Have you applied?
P: I tried online but the internet at the library keeps cutting out.
C: Any other help you want?
P: Insurance. Internet, honestly, if there's anything. And gas money for these drives.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("health_coverage;phone_internet;transportation", "Insurance. Internet, honestly, if there's anything. And gas money for these drives.", False),
    pregnancy_status=("pregnant", "You're 15 weeks.", False),
    due_date=("2027-05-28", "You're 15 weeks.", True),
    adults_in_household=("2", "we run cattle", True),
    children_ages=("2;5;8", "2, 5 and 8", False),
    income_earned_monthly=("3500", "maybe 3,500 a month in a good month", True),
    housing_status=("stable", None, True),
    transport_barrier=("no", "You drove an hour to get here?", True),
    insurance=("none", "We let it go", False),
    employment=("self_employed", "we run cattle", False),
    pfml_self_employed_opt_in=("no", None, True),
    first_pregnancy=("FALSE", "I've got three already", False),
    age=("37", None, True),
    transport=("car", "Hour and ten.", False),
    zip=("99114", None, True), county=("Stevens", None, True),
), extra=dict(modality="no cell service or home internet; in person in town or mail", identity="ranch family, frontier rural")),

dict(id="AMB-25", place="Seattle (Georgetown / SODO)", transcript="""\
C: I'm glad you came in. You're about 26 weeks by the ultrasound.
P: Okay. I didn't know.
C: Where are you staying?
P: My car, mostly, by the stadiums. Sometimes a friend's couch.
C: Are you using anything right now?
P: Fentanyl, smoking. I'm trying to cut down. I want to stop for the baby.
C: We can help with that, there's medication that's safe in pregnancy. Do you have Apple Health?
P: I think it lapsed. I'm not sure.
C: Any kids?
P: No. This is my first.
C: Are you eating?
P: Not much. Food banks sometimes. I run out all the time.
C: What do you want help with first?
P: A place to stay. Food. And whatever that medicine is.
""", fields=dict(
    language=("English", None, False),
    help_wanted=("housing;food;health_coverage", "A place to stay. Food.", False),
    pregnancy_status=("pregnant", "You're about 26 weeks", False),
    due_date=("2027-03-12", "You're about 26 weeks", True),
    adults_in_household=("1", None, True),
    children_ages=("", "No. This is my first.", False),
    income_earned_monthly=("0", None, True),
    income_other_monthly=("0", None, True),
    hvs_worried_food=("often", "I run out all the time.", False),
    hvs_food_ran_out=("often", "I run out all the time.", False),
    housing_status=("no_steady_place", "My car, mostly, by the stadiums.", False),
    insurance=("not_sure", "I think it lapsed. I'm not sure.", False),
    employment=("not_working", None, True),
    first_pregnancy=("TRUE", "This is my first.", False),
    risk_factors=("substance_use", "Fentanyl, smoking.", False),
    age=("27", None, True),
    transport=("car", "My car, mostly", False),
    zip=("98108", None, True), county=("King", None, True),
), extra=dict(modality="walk-in, low barrier; no fixed address", identity="unsheltered; active substance use")),

dict(id="AMB-26", place="Auburn", transcript="""\
C: Iakwe. The Marshallese interpreter is on the phone.
I: She says iakwe. She is 34 weeks.
C: Your sugars are high. Are you taking the insulin?
I: She says sometimes. The insulin pen costs a lot. She was told she has Apple Health but the pharmacy said no.
C: We'll look into that today. Who's at home?
I: Her husband, his brother, and their four kids, 1, 4, 7 and 9. The men work at a warehouse, about 4,000 together.
C: Food?
I: Sometimes the food runs out.
C: Getting here?
I: The bus. Sometimes she has no money for the bus.
C: What would help?
I: Help with insurance so she can get the insulin. Food. Rides.
""", fields=dict(
    language=("Marshallese", "The Marshallese interpreter is on the phone.", False),
    help_wanted=("health_coverage;food;transportation", "Help with insurance so she can get the insulin. Food. Rides.", False),
    pregnancy_status=("pregnant", "She is 34 weeks.", False),
    due_date=("2027-01-15", "She is 34 weeks.", True),
    adults_in_household=("3", "Her husband, his brother", False),
    children_ages=("1;4;7;9", "four kids, 1, 4, 7 and 9", False),
    income_earned_monthly=("4000", "about 4,000 together", True),
    hvs_worried_food=("sometimes", "Sometimes the food runs out.", True),
    hvs_food_ran_out=("sometimes", "Sometimes the food runs out.", False),
    housing_status=("stable", None, True),
    transport_barrier=("yes", "Sometimes she has no money for the bus.", False),
    insurance=("not_sure", "She was told she has Apple Health but the pharmacy said no.", True),
    employment=("not_working", None, True),
    first_pregnancy=("FALSE", "their four kids", False),
    risk_factors=("diabetes;high_risk_pregnancy", "Your sugars are high.", True),
    age=("34", None, True),
    transport=("public_transit", "The bus.", False),
    zip=("98002", None, True), county=("King", None, True),
), extra=dict(modality="Marshallese interpreter; phone or in person", identity="Marshallese (COFA); community-based")),
]
