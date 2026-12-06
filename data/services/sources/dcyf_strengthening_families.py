"""DCYF Strengthening Families 'Services by County': state-funded home visiting and community-based child abuse
prevention (parenting, perinatal mental health) programs, one record per organization and program.

The list is a PDF linked from DCYF's Home Visiting Services Account page. Python's standard library cannot read
PDF text, so the list is transcribed by hand into curated/dcyf_strengthening_families.csv (re-check against the PDF
when its sha256 changes). Optional url/phone columns are filled only from the organization's own site.
"""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_county, norm_phone, norm_url, stable_id
from lib.schema import make_record, prog

PDF = "https://www.dcyf.wa.gov/sites/default/files/pdf/HV-ArrayServices.pdf"
SOURCE = {
    "id": "dcyf_strengthening_families",
    "name": "Strengthening Families Washington: services by county (home visiting, parenting and perinatal mental health)",
    "publisher": "WA Department of Children, Youth, and Families (DCYF)",
    "url": PDF,
    "landing_url": "https://dcyf.wa.gov/services/child-dev-support-providers/home-visiting/hvsa",
    "license": "Public state publication (facts: program names and counties). Attribute DCYF.",
    "terms_note": "Public PDF linked as 'Services by County' from the HVSA page; we copy names, models and counties only.",
    "refresh": "No date in the PDF; linked from the live HVSA page on 2026-12-05 (sha256 2d63b4a737629f24...). Re-check quarterly.",
    "checked_on": "2026-12-05",
    "check_notes": "Home Visiting and Community Based Child Abuse Prevention sections transcribed (60 org-program rows). "
                   "Tribal government programs (Cowlitz Indian Tribe, Lummi, Suquamish, Tulalip, Nisqually) are not "
                   "imported (a state list, not the tribes' own pages). Concrete Supports section used only to find diaper and baby supply orgs.",
    "status": "PASS",
}
CSV = ROOT / "curated" / "dcyf_strengthening_families.csv"
MODELS = {
    "PAT": "Parents as Teachers home visiting",
    "NFP": "Nurse-Family Partnership home visiting",
    "ParentChild+": "ParentChild+ home visiting",
    "EHS": "Early Head Start home visiting",
    "STEEP": "STEEP (Steps Toward Effective, Enjoyable Parenting) home visiting",
    "ESSS": "Early Steps to School Success home visiting",
    "Outreach Doula": "Outreach doula home visiting",
    "Family Spirit": "Family Spirit home visiting",
}
HV_NOTE = ("State-funded home visiting: education, resources and personalized guidance in the home to build parenting "
           "skills and child development and connect families to services (DCYF).")
CBCAP_NOTE = "State-funded community-based child abuse prevention program: parent education and support (DCYF)."
PMH_NOTE = ("State-funded perinatal mental health program (prenatal to two years postpartum): emotional well-being, "
            "screening pathways and links to community support (DCYF). Contact the organization for what it offers.")


def fetch(raw_dir):
    pass  # transcribed list; see module docstring


def normalize(raw_dir):
    out = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            org, model, section = clean(r["org"]), clean(r["model"]), r["section"]
            counties = [c for c in (norm_county(x) for x in r["counties"].split(";")) if c]
            tags, programs, modality = ["parenting_support"], [], []
            if section == "home_visiting":
                name, note, modality = f"{org} - {MODELS[model]}", HV_NOTE, ["home_visit"]
                if model in ("NFP", "Outreach Doula"):
                    tags.append("pregnant_postpartum_program")
                if model == "Outreach Doula":
                    tags.append("doula")
                if model == "NFP":
                    programs.append(prog("nurse_family_partnership", "delivers"))
                if model == "EHS":
                    tags.append("early_head_start")
                    programs.append(prog("early_head_start", "delivers"))
            elif "Perinatal Mental Health" in model:
                name, note, tags = f"{org} - perinatal mental health program", PMH_NOTE, ["perinatal_mental_health"]
            else:
                name, note = f"{org} - {model}", CBCAP_NOTE
                if "Legal" in model:
                    tags.append("legal_aid")
            out.append(make_record(
                id=stable_id(SOURCE["id"], section, org, model),
                name=name, org=org, service_tags=tags, programs=programs,
                county=counties[0] if len(counties) == 1 else None, service_area=counties,
                phone=norm_phone(r.get("phone")), url=norm_url(r.get("url")) or PDF,
                eligibility_notes=note + (f" Serves {', '.join(counties)} {'county' if len(counties) == 1 else 'counties'}."),
                modality=modality,
                attributes={"dcyf_section": section, "model": model},
                source_id=SOURCE["id"], source_url=PDF,
                retrieved_at="2026-12-05T00:00:00+00:00", license=SOURCE["license"],
            ))
    return out
