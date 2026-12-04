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

TBD: error format, versioning, rule-set version in response.
