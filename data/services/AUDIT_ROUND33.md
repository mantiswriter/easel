# Round 33 quality audit (2026-12-06)

This is a small round: one fix, and no rows or programs added or removed.

Round 32 found five NEW Health rows from the HRSA health center list whose phone was an old clinic number:
- Chewelah Medical;
- Loon Lake Medical;
- Springdale Medical;
- Lake Spokane Medical;
- Selkirk Medical.

The phone was changed only after checking that NEW Health's own site no longer lists the old numbers. The site's
robots.txt allows access, and the fetcher read it.
- **NEW Health's locations page and all 12 of its `/location/` pages** list only the central number,
  (509) 935-6004. Each page also shows the site's address.
- **None of these pages shows any of the five old numbers.** The old numbers appear only in dated news and event posts
  (flu clinics, COVID-19 announcements, community events).

Each of the five rows now uses (509) 935-6004, through a `set_phone` override in `curated/audit_overrides.csv`.
Their links weren't changed.

## Checks

- Services tests: 90 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes.
- Build: 3,746 rows, all audit overrides applied (none missing), 47 phones fixed in total.
