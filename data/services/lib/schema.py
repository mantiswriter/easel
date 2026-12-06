"""The common service-location record. Every source normalizes into this shape."""
from __future__ import annotations

# name -> (type, required, description)
FIELDS = {
    "id": ("str", True, "Stable ID: '<source_id>:<source record id or hash>'"),
    "name": ("str", True, "Site or service name as the public would recognize it"),
    "org": ("str", False, "Operating organization, if different from name"),
    "sector": ("str", False, "Who runs it, from lib/taxonomy.py SECTORS. Null when the source is a "
                             "government directory that mixes public, nonprofit and private operators"),
    "service_tags": ("list[str]", True, "Tags from lib/taxonomy.py SERVICE_TAGS"),
    "programs": ("list[dict]", False, "[{program_id, relation}] linking to engine program IDs"),
    "address": ("str", False, "Street address (null for phone-only / county-wide services)"),
    "city": ("str", False, ""),
    "state": ("str", True, "Always 'WA' after validation"),
    "zip": ("str", False, "5-digit ZIP"),
    "county": ("str", False, "WA county name without 'County'"),
    "county_inferred": ("bool", False, "True if county was filled from ZIP by the builder"),
    "service_area": ("list[str]", False, "Counties served, or ['statewide']"),
    "lat": ("float", False, "WGS84"),
    "lon": ("float", False, "WGS84"),
    "phone": ("str", False, "(XXX) XXX-XXXX"),
    "email": ("str", False, "Organization mailbox only (info@, intake@, office@...), from the org's own page via an "
                            "evidence claim. Never a named person's address (lib/common.py is_org_mailbox)"),
    "url": ("str", False, ""),
    "languages": ("list[str]", False, "Languages other than English, if the source lists them"),
    "hours": ("str", False, "Free text, only if the source gives it"),
    "eligibility_notes": ("str", False, "Short plain-language note from the source"),
    "attributes": ("dict", False, "Source-specific extras (slots, payment types, ...)"),
    "modality": ("list[str]", False, "How people use it: in_person / phone / virtual / home_visit (MODALITIES). Only "
                                     "from the source or a rule in lib/enrich.py; blank = unknown"),
    "fit_tags": ("list[str]", False, "Identity fit the organization itself states: lgbtq_affirming, culturally_specific, "
                                     "faith_based (FIT_TAGS). Never inferred from a name"),
    "culturally_specific_for": ("list[str]", False, "Communities a culturally specific service names, in its own words"),
    "access_mode": ("str", False, "walk_in / appointment / walk_in_or_appointment / referral_only (ACCESS_MODES)"),
    "cost": ("str", False, "free / sliding_scale (COSTS). Blank = unknown"),
    "id_required": ("str", False, "yes / no, only when the source says so"),
    "transit_access": ("str", False, "Reserved: near a transit stop. Blank until a transit dataset is joined"),
    "waitlist_status": ("str", False, "open / waitlist / closed, only from a dated source"),
    "accepts_apple_health": ("str", False, "yes when the source lists Medicaid/Apple Health as accepted payment"),
    "access_basis": ("str", False, "Where the access/cost/modality values come from (rule or page)"),
    "populations_served": ("list[str]", False, "Who the org says it serves, in its own words (e.g. 'families with "
                                               "children under 5'). From evidence/ claims only"),
    "eligibility_requirements": ("str", False, "Requirements the org states (residency, income, referral...). From "
                                               "evidence/ claims only"),
    "evidence": ("dict", False, "field -> [{value, quote, url, confidence, needs_human_review}] for values that came "
                                "from evidence/characteristics.jsonl; every quote was found verbatim on the page"),
    "access_badges": ("list[str]", False, "Plain-language easy-access signs confirmed for this site (BADGES)"),
    "burden_score": ("int", False, "0-100: share of access signs CONFIRMED easy. Unknown counts as not confirmed"),
    "burden_inputs": ("dict", False, "factor -> 'yes' / 'no' / 'unknown', and what each was based on"),
    "review_links": ("dict", False, "Search links to public reviews {google_maps, yelp, reddit}. Links only: "
                                    "Google, Yelp and Reddit terms do not allow copying or storing review text or ratings"),
    "community_feedback": ("str", False, "Short feedback note we may reuse (e.g. from our own navigators), with who "
                                         "and when. Never copied from Google, Yelp or Reddit"),
    "source_id": ("str", True, "Key in sources registry"),
    "source_name": ("str", True, "Human-readable dataset name the row came from"),
    "source_publisher": ("str", True, "Agency or organization that publishes that dataset"),
    "source_record_id": ("str", False, "ID in the source system, if any"),
    "source_url": ("str", True, "URL the record was fetched from"),
    "retrieved_at": ("str", True, "ISO 8601 time we downloaded it"),
    "source_updated_at": ("str", False, "Date the source says the data was last updated"),
    "license": ("str", True, "Short license / terms label"),
}

REQUIRED = [k for k, v in FIELDS.items() if v[1]]


def make_record(**kw) -> dict:
    unknown = set(kw) - set(FIELDS)
    if unknown:
        raise KeyError(f"unknown record fields: {sorted(unknown)}")
    rec = {k: None for k in FIELDS}
    rec.update(kw)
    for k in ("service_tags", "programs", "service_area", "languages", "modality", "fit_tags", "culturally_specific_for",
              "populations_served", "access_badges"):
        rec[k] = rec[k] or []
    rec["attributes"] = rec["attributes"] or {}
    rec["review_links"] = rec["review_links"] or {}
    rec["evidence"] = rec["evidence"] or {}
    rec["burden_inputs"] = rec["burden_inputs"] or {}
    rec["state"] = rec["state"] or "WA"
    rec["county_inferred"] = bool(rec["county_inferred"])
    return rec


def prog(program_id: str, relation: str) -> dict:
    return {"program_id": program_id, "relation": relation}
