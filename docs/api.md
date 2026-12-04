# API (stub)

## `POST /eligibility`

**Request**: an intake object (fields in [`intake-fields.md`](intake-fields.md)). Unknown fields may be omitted.

```json
{
  "pregnancy_status": "pregnant",
  "due_date": "2027-04-15",
  "household_size": 3,
  "state": "CA",
  "zip": "94110",
  "household_income_monthly": 2800,
  "age": 24
}
```

**Response**

```json
{
  "now": [
    { "program": "wic", "reasons": [{ "rule_id": "wic-ca-income-001", "source_doc": "...", "page": 3, "source_quote": "..." }] }
  ],
  "later": [
    { "program": "paid_family_leave", "starts": "2027-04-15", "reasons": [] }
  ],
  "missing_info": [
    { "program": "medicaid_pregnancy", "fields": ["immigration_status"] }
  ],
  "not_eligible": []
}
```

### Optional: `sites` (proposed, Lane D)

When the request includes `county` and `zip` (and optionally `help_wanted`, `language`, `transport`,
`lgbtq_affirming`), the response can add nearby service sites ranked by `data/services/recommend.py`:

```json
"sites": {
  "top": [
    { "service_id": "hrsa_health_centers:…", "name": "…", "why": "you asked for help with health coverage; sliding fee",
      "needs_met": ["health_coverage"], "eligibility": "eligible_now", "distance_km": 0.8, "modality": ["in_person"],
      "phone": "(509) 454-4143", "source_url": "…" }
  ],
  "excluded": [
    { "program": "wic", "sites": 12, "reason": "Income $6430 > $5088 for 4.", "rule_ids": ["cfr-7-246-7", "doh-wic-eligibility"] }
  ],
  "unmet_needs": ["baby_supplies"]
}
```

`excluded` lists only clearly-ineligible programs tied to the person's needs, with the same rule ids as `not_eligible`.
Affects Lane B (API adds the block) and Lane C (results page). Not wired into the API yet.

TBD: error format, versioning, rule-set version in response.
