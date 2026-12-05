#!/usr/bin/env bash
# Download the sources marked PASS in data/SOURCES.md into data/sources/raw/.
# Run from the repo root: bash data/fetch_sources.sh
# URLs on app.leg.wa.gov use the Legislature's standard "&full=true&pdf=true" pattern;
# if one fails, open the cite page in a browser and save it manually.
set -u
OUT="$(dirname "$0")/sources/raw"
mkdir -p "$OUT"
DATE="$(date +%Y-%m-%d)"

fetch() { # id url ext
  local f="$OUT/$1.$3"
  if curl -fsSL --max-time 60 -A "eligibility-navigator-hackathon" -o "$f" "$2"; then
    echo "ok   $1 ($(wc -c <"$f") bytes)"
    echo -e "$1\t$2\t$DATE" >> "$OUT/RETRIEVED.tsv"
  else
    echo "FAIL $1 $2"; rm -f "$f"
  fi
}

fetch wac-182-505-0115            "https://app.leg.wa.gov/wac/default.aspx?cite=182-505-0115&pdf=true" pdf
fetch hca-income-standards-2026-04 "https://www.hca.wa.gov/assets/free-or-low-cost/income-standards-20260401.pdf" pdf
fetch hca-apc-webinar-2026-03     "https://www.hca.wa.gov/assets/free-or-low-cost/fpo-apc-webinar-march-2026.pdf" pdf
fetch doh-wic-eligibility         "https://www.doh.wa.gov/WICEligibility" html
fetch cfr-7-246-7                 "https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-7?part=246&section=246.7" html
fetch wac-388-478-0060            "https://app.leg.wa.gov/wac/default.aspx?cite=388-478-0060&pdf=true" pdf
fetch wsr-26-02-071               "https://lawfilesext.leg.wa.gov/Law/WSR/2026/02/26-02-071.htm" html
fetch rcw-50a-15-010              "https://app.leg.wa.gov/RCW/default.aspx?cite=50A.15.010&pdf=true" pdf
fetch pfml-faq-eligibility        "https://paidleave.wa.gov/question/who-is-eligible-for-paid-family-and-medical-leave-can-part-time-or-seasonal-employees-take-leave/" html
fetch hca-mss-icm-bg-2026-01      "https://www.hca.wa.gov/assets/billers-and-providers/MSS-ICM-bg-20260101.pdf" pdf
fetch hhs-fpl-2026                "https://www.govinfo.gov/content/pkg/FR-2026-01-15/html/2026-00755.htm" html
fetch wac-388-400-0055            "https://app.leg.wa.gov/wac/default.aspx?cite=388-400-0055&pdf=true" pdf
fetch cfr-45-1302-12              "https://headstart.gov/policy/45-cfr-chap-xiii/1302-12-determining-verifying-documenting-eligibility" html
fetch wac-388-414-0001            "https://app.leg.wa.gov/wac/default.aspx?cite=388-414-0001&pdf=true" pdf
fetch dshs-eaz-basic-food-ce      "https://www.dshs.wa.gov/book/export/html/823" html
