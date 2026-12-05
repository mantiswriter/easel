"""Fill access, modality and fit fields from verified per-source rules. Never guesses: a value is set only
when the source row, or a published program rule cited in BASIS, says it. Everything else stays blank."""
from __future__ import annotations

BASIS = {
    "hrsa_sliding_fee": "HRSA Health Center Program Compliance Manual ch. 9: health centers must have a sliding fee "
                        "discount program and 'no patient shall be denied service due to an individual's inability to pay' "
                        "(https://bphc.hrsa.gov/compliance/compliance-manual/chapter9)",
    "head_start_no_fee": "45 CFR 1302.18(a): 'A program must not charge eligible families a fee to participate in Head Start' "
                         "(https://www.ecfr.gov/current/title-45/subtitle-B/chapter-XIII/subchapter-B/part-1302/subpart-A/section-1302.18). "
                         "Child care partnership sites may charge for extra hours (1302.18(b))",
    "address_in_person": "Source lists a street address for the site",
    "nemt_phone": "HCA broker directory: call the broker for your county to schedule a ride",
    "samhsa_payment": "FindTreatment.gov 'payment accepted' lists Medicaid",
    "curated": "Read on the row's source_url page",
    "hca_mss_settings": "HCA First Steps MSS/ICM directory says where each provider serves (office, home, alternate "
                        "locations, telehealth)",
    "first_steps_apple_health": "HCA First Steps enhanced services page: MSS is for people 'pregnant or up to 60 days "
                                "postpartum and receiving Apple Health' (https://www.hca.wa.gov/free-or-low-cost-health-care/"
                                "i-need-medical-dental-or-vision-care/first-steps-enhanced-services)",
}


def _add(r, field, value):
    if value and value not in r[field]:
        r[field].append(value)


def _basis(r, key):
    b = BASIS[key]
    r["access_basis"] = b if not r.get("access_basis") else (r["access_basis"] if b in r["access_basis"] else r["access_basis"] + " | " + b)


def enrich(r: dict) -> dict:
    src = r["source_id"]
    if src == "hca_first_steps_mss":
        st = r["attributes"].get("service_settings") or []
        for k, v in (("office", "in_person"), ("home", "home_visit"), ("telehealth", "virtual")):
            if k in st:
                _add(r, "modality", v)
        _basis(r, "hca_mss_settings")
        r["accepts_apple_health"] = "yes"
        _basis(r, "first_steps_apple_health")
    elif r.get("address") and src != "hca_nemt_brokers":
        if not r["modality"]:
            _add(r, "modality", "in_person")
            _basis(r, "address_in_person")
    if src == "hrsa_health_centers":
        r["cost"] = r.get("cost") or "sliding_scale"
        _basis(r, "hrsa_sliding_fee")
    elif src == "headstart_locator":
        r["cost"] = r.get("cost") or "free"
        _basis(r, "head_start_no_fee")
    elif src == "hca_nemt_brokers":
        _add(r, "modality", "phone")
        _basis(r, "nemt_phone")
    elif src == "samhsa_findtreatment":
        pay = (r["attributes"].get("payment_accepted") or "").lower()
        if "medicaid" in pay:
            r["accepts_apple_health"] = "yes"
            _basis(r, "samhsa_payment")
    elif src == "curated" and (r["modality"] or r["access_mode"] or r["cost"] or r["fit_tags"] or r["id_required"]):
        _basis(r, "curated")
    return r
