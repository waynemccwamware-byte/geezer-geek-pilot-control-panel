# Link-preview card (og-image)

`card.html` is the source for `site/og-image.png` and, opened as `card.html#es`, `site/og-image-es.png` (1800×945).
Since Control Panel v1.47 (10-Dec-2026) it is built, not hand-edited:

    python3 build_card.py ../../site/index.html card.html 12

It takes four of the Control Panel's own card graphics: the 3-D airstrip (frame 12 baked in, so the whole traffic
pattern shows), the Emergency Airstrips course redrawn over all of Baja by `em_map.py` (no sea, cut edges faded;
land = `baja-land.geojson`, Natural Earth 50 m, public domain), the weather bars (smaller) and the accident funnel
(no X axis). Layout and title live in `card_tpl.html`. Pass `-1` instead of `12` to keep the 3-D view animated (for a video).

Render at 1200×630, device scale 1.5 (IBM Plex Sans 700), then bump `?v=` on og:image in `site/index.html`.
`card-tiles-v7.html` is the previous card (tile list, v1.41).

## iMessage loop (v1.48)

`python3 build_card.py ../../site/index.html anim.html -1` keeps the graphics animated (3-D turn limited to frames 12-30 so the
whole pattern stays in view; both loops 12 s), then `python3 render_video.py anim.html ../../site/og-video.mp4` (and `... og-video-es.mp4 es`).
Bump `?v=` on og:video. Only iMessage plays it; other apps use og-image.png.
