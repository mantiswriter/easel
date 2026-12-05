# Data (Lane D)

Source program documents and reviewed rules. Synthetic data only.

## Program sources

- [`SOURCES.md`](SOURCES.md): manifest of Washington sources with status (PASS / LINK ONLY / UNCERTAIN / REJECTED).
- [`VERIFICATION.md`](VERIFICATION.md): what was checked, corrections, and open items.
- [`reference/wa_income_limits.json`](reference/wa_income_limits.json): verified income thresholds (reference only; rules still need verbatim quotes).
- `fetch_sources.sh`: downloads the PASS sources into `sources/raw/`. Run `bash data/fetch_sources.sh` from the repo root.

## Local services database

[`services/`](services/README.md): rebuildable WA service-location directory (SQLite/CSV/JSON) from open
sources, linked to program IDs. `python3 data/services/build.py --fetch`.
