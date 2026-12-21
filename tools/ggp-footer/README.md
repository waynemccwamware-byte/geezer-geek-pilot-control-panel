# GGP shared footer (master)

`ggp_footer.py` holds the one and only copy of the footer used by every GeezerGeek Pilot app
(App Conventions §5, §6a, §6b). It is not published: Netlify serves only `site/`.

Each app's `index.html` carries three marker-delimited blocks that this script rewrites:

| Block | Where | Contents |
|---|---|---|
| `GGP-FOOTER-CSS` | just before `</head>` | footer styles (own color values, so the Quiz and the Control Panel match) |
| `GGP-FOOTER` | where the footer sits | back link, optional app links, credit line, share pill, optional install pill |
| `GGP-FOOTER-JS` | just before `</body>` | share script (always shares the Control Panel) and the Control Panel's open counter |

What the blocks do:
- The share pill ("Share GeezerGeek Pilot Apps with pilot friends") shares
  https://geezer-geek-pilot-control-panel.netlify.app/ from every app. Any other button given the
  class `ggp-share` does the same (the Quiz's top-bar and debrief buttons). Shares of data, such as
  Weather's "Share Analysis Results" or Piston's "Share comparison", are app code and are not touched.
- Only the Control Panel shows "Opened N times" (Tally, `wamware/geezer-geek-pilot-control-panel`).
  The apps keep their own counter code and count silently. Since v1.4 the count is a subtle link
  (`count_href`) to `site/stats/`, a public page that reads every app's counter without bumping it.
- v1.6: a feedback pill ("Feedback to GeezerGeek Pilot" from v1.7) opens the user's email app with a message to Wayne, subject
  "GeezerGeek feedback: <label>" and an empty body (v1.8). If no email app opens, it shows the address with a Copy button.
  The address is assembled in the script, not written in the page. The Control Panel has its own
  button under the purpose line (class `ggp-feedback`, same handler) instead (`feedback=False`).
- v1.12: every app also hits a shared Tally counter, `wamware/ggp-all`, whose `visitor` is unique
  visitors across all the apps (from 10-Nov-2026). The stats page and the airports map are not apps and skip it
  (`all_count=False`, written as `data-ggp-all="off"` on the footer).
- v1.22: "Data sources" in the credit line (after Reference Materials) links to the Control Panel page site/data-sources/: where the 3-D apps get
  their terrain, imagery, buildings, obstacles, trees, airports, airspace and approaches (Wayne, 20-Dec-2026).
- v1.9: a "YouTube intros to the apps" pill links to the GeezerGeek Pilot Apps playlist (new tab).
  The Control Panel has its own button beside the feedback button instead (`videos=False`).
- v1.17 (02-Dec-2026): every app loads the shared app-to-app nav `‹ All Apps ›` (`site/ggp-nav.js` on the Control Panel,
  App Conventions §4a): the JS block ends with its `<script … defer>` tag and the head block styles `.ggp-nav-row`.
  The nav's code and the app order live only in `ggp-nav.js`. Each app also needs, at the top left of its header,
  `<div class="ggp-nav-row"><nav id="ggpNav" class="ggp-nav" aria-label="GeezerGeek Pilot apps"></nav></div>`
  (placed by hand; `--check` reports an app without it). `nav=False` for the Control Panel, the stats page and the airports map.
  A page area that handles its own sideways swipes gets `data-ggp-noswipe`.
- v1.18 (04-Dec-2026): a floating Feedback button at the bottom right of every app and the Control Panel, built by the JS block
  (trialled in Mexican Airstrips v1.19). Round icon on phones, icon + "Feedback" wider; × hides it for the browser session.
  It fades out while any `.ggp-feedback` pill/button is on screen, while the map is expanded (`body.map-big`), or while a
  full-screen cover or `<dialog open>` is up, and lifts above `.leaflet-control`, `.maplibregl-ctrl` and anything marked
  `data-ggp-fab-avoid` (Clearance Delivery's Push to talk). Its email = the pill's subject plus one context line (app, `.ver`,
  device, OS, browser, window size). The footer carries `data-ggp-app` (the label) and, with `fab=False`, `data-ggp-fab="off"`
  (stats page, airports map). The pill's email is unchanged (subject only).
- v1.20 (11-Dec-2026): the floating Feedback button no longer bobs on iPhone: its lift above map controls / `data-ggp-fab-avoid`
  is worked out without clearing the transform first, and set only when it changes (v1.19 re-set it every 0.7 s and Safari
  animated each reset). Rolled out to Fly the Route first.
- v1.21 (13-Dec-2026): counting only real visits, plus where from. The head block starts with a guard that sets
  `window.ggpCount = {ok, why}`; previews (host with `--`), local copies, automated browsers (`navigator.webdriver`) and a
  browser marked with `?ggp-me=1` (undo `?ggp-me=0`, per app) aren't counted: there every Tally POST is turned into a
  read-only GET, so the apps' own counter code needs no change. Counted pages also send a where-from ping
  (`ggpSend('')`) to the Control Panel's `/api/hit` (`netlify/functions/hit.mjs`), and every `.ggp-share` tap sends how it
  ended (share sheet, copied, email, cancelled). The Open Counts page shows both under "Where from". On a Control Panel
  preview, `?ggp-count-test=1` sends to that preview's own `/api/hit`, which writes to a separate test store.
  Fly the Approach — at any Airport joins the master's APPS (it carried a hand copy of v1.20 with Mexican Airstrips'
  feedback label); SITES gains the two Fly apps.
- v1.21 (13-Dec-2026): counting only real visits, plus where from. The head block starts with a guard that sets
  `window.ggpCount = {ok, why}`; previews (host with `--`), local copies, automated browsers (`navigator.webdriver`) and a
  browser marked with `?ggp-me=1` (undo `?ggp-me=0`, per app) aren't counted: there every Tally POST is turned into a
  read-only GET, so the apps' own counter code needs no change. Counted pages also send a where-from ping
  (`ggpSend('')`) to the Control Panel's `/api/hit` (`netlify/functions/hit.mjs`), and every `.ggp-share` tap sends how it
  ended (share sheet, copied, email, cancelled). The Open Counts page shows both under "Where from". On a Control Panel
  preview, `?ggp-count-test=1` sends to that preview's own `/api/hit`, which writes to a separate test store.
  Fly the Approach — at any Airport joins the master's APPS (it carried a hand copy of v1.20 with Mexican Airstrips'
  feedback label); SITES gains the two Fly apps.
- `zoom90` (APPS option, 21-Dec-2026): on computers (≥ 900 px wide, mouse/trackpad) the head block adds
  `html{ zoom:.9 }`, the page at 90% as Cmd-minus draws it; phones and tablets unchanged. Off by default; switch an app on
  when it is next worked on, after checking its maps, 3-D, charts and anything placed from getBoundingClientRect or
  pointer positions in Chrome and Safari (Safari may give rects without the zoom: divide by rect.width / offsetWidth, as
  the Control Panel's Jump to app menu does). The Control Panel has the same rule in its own CSS (v1.60).
- The Control Panel maps the footer's colors to its light/dark tokens with one rule in its own CSS
  (`body .ggp-footer { --ggp-amber: var(--amber); … }`).

## Changing the footer

1. Clone all the app repos listed in `APPS` side by side in one folder (twelve repos as of 23-Nov-2026).
2. Edit the templates or `APPS` in `ggp_footer.py` and bump `VERSION`.
3. `python3 ggp_footer.py <folder>` rewrites the blocks; `--check` only reports drift.
4. Commit and push each repo; every push redeploys that site.
5. Update §5/§6 and the change log in the App Conventions doc.

## Adding a new app

Add it to `APPS`, then put empty markers in its `index.html` and run the script:

```html
<!-- GGP-FOOTER-CSS START --><!-- GGP-FOOTER-CSS END -->   (before </head>)
<!-- GGP-FOOTER START --><!-- GGP-FOOTER END -->           (where the footer goes)
<!-- GGP-FOOTER-JS START --><!-- GGP-FOOTER-JS END -->     (before </body>)
```
