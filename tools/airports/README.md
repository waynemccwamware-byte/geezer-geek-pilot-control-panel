# Airports Visited (site/airports/) — build tools, not published

`refresh.py` rebuilds `site/airports/index.html` from ForeFlight logbook pages (connector
`list_logbook_entries` results saved as JSON). See its header for usage, files and limits.

- Monthly scheduled task (1st of each month): fetch entries from `state.json` last_run minus 60 days,
  run `refresh.py` with OurAirports' airports.csv, push to main.
- Start clean: pass every logbook page with `--full`.
- The repo is public: no flight dates are stored here, only first-visit years, flight counts and
  entry IDs already counted.
- `make_basemap.mjs` regenerates `geo.json` (npm world-atlas@2, us-atlas@3, topojson-client@3, d3-geo@3).

22-Nov-2026: template.html re-synced from the live page (it had fallen behind at v1.2; the embed/tour/cue
features of v1.3–v1.4 now live in it). Seven airports Wayne back-filled into old entries after a FlySto
cross-check (MRLB, MM45, KRTN, KBMT, MBPV, MMLM, MX-1804) were added to airports.json by hand, since
refresh.py does not re-count edited entries.

29-Nov-2026 (v1.6): "Hours by aircraft type" donut under the map. refresh.py now also keeps hours.json
(total time per type family per year, and which type families flew into each airport; no dates). Subtypes are
combined (Wayne): all 172s = C172, T182 = C182, SR22T = SR22, P32R = PA32, C152 = C150. Families come from the
connector's aircraft_info type designator, or TAILTYPE in refresh.py for tails it has no info for; a new tail
it can't place is filed as OTHER and reported as "NEW TYPE" so it can be added to TAILTYPE/TYPE_LABEL.
Rebuild the hours from scratch with every logbook page and --hours-full. Baseline built 29-Nov-2026 from all
1,150 entries: 3,791.9 hrs, which matches ForeFlight's logbook totals less 9.4 hrs of simulator time.

20-Dec-2026 (v1.7): "Flight hours by year" stacked bar chart (same type colors as the donut; tap a bar to show only
that year; the current year is marked * "through" the snapshot date). Both charts now say "flight hours" (Wayne's
wording) for logbook total time.
