#!/usr/bin/env python3
"""GeezerGeek Pilot daily service check + counter history (run by .github/workflows/service-check.yml).

Checks, read-only (nothing here bumps a counter or changes an app's data):
  1. every app page loads and still carries the shared footer
  2. every Tally counter answers (GET /counters/wamware/<key> only reads)
  3. each app's own Netlify function answers with real data, and FAA data is inside its cycle
  4. the outside sources the apps or their functions pull from (FAA, NOAA, CDNs)
  5. every app is in every one of this repo's app lists (app_lists.py; also run on every push)

  python3 check.py                       # checks only; report to stdout, exit 1 if anything failed
  python3 check.py --history FILE.json   # also append today's counter snapshot to FILE.json

Standard library only. Each request is retried once after 20 s so a brief blip doesn't raise an alarm.
"""
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request

import app_lists

UA = 'Mozilla/5.0 (GeezerGeek Pilot daily service check; +https://geezer-geek-pilot-control-panel.netlify.app/)'
TALLY = 'https://tally.yuki.sh/counters/wamware/'

APPS = {   # Tally key -> live site
    'geezer-geek-pilot-control-panel': 'https://geezer-geek-pilot-control-panel.netlify.app/',
    'claude-foreflight-primer': 'https://claude-foreflight-primer.netlify.app/',
    'airfield-kml-builder': 'https://airfield-kml-builder.netlify.app/',
    'emergency-airstrips-mexico': 'https://emergency-airstrips-mexico.netlify.app/',   # 24-Nov-2026
    'piston-ga-stats': 'https://piston-ga-stats.netlify.app/',
    'tracking-piston-ga-accidents': 'https://tracking-piston-ga-accidents.netlify.app/',   # 25-Nov-2026
    'weather-history-probability': 'https://weather-history-probability.netlify.app/',
    'digital-autopilots-quiz': 'https://digital-autopilots-quiz.netlify.app/',
    'calibrating-plan-to-actual': 'https://calibrating-plan-to-actual.netlify.app/',   # 01-Dec-2026
    'tec-route-lookup': 'https://tec-route-lookup.netlify.app/',
    'clearance-delivery': 'https://clearance-delivery.netlify.app/',
    'atc-chair-fly-trainer': 'https://atc-chair-fly-trainer.netlify.app/',
    'days-flight-schedule': 'https://days-flight-schedule.netlify.app/',
    'fuel-to-add': 'https://fuel-to-add.netlify.app/',
    'fly-the-route': 'https://fly-the-route.netlify.app/',   # 10-Dec-2026
    'fly-the-approach-at-any-airport': 'https://fly-the-approach-at-any-airport.netlify.app/',   # 12-Dec-2026
    'checklist-outside-usa': 'https://checklist-outside-usa.netlify.app/',   # 30-Dec-2026
}
COUNTERS = list(APPS) + ['ggp-all']   # ggp-all: shared counter, its visitor = unique visitors across all apps
# 25-Nov-2026 (footer v1.15): ggp-es = page opens in Spanish across the apps (visitor = Spanish users);
# ggp-es-picked = times someone switched a page to Español
COUNTERS += ['ggp-es', 'ggp-es-picked']

# Outside sources (a small ranged GET, so big files aren't downloaded)
UPSTREAMS = [
    ('FAA preferred routes CSV (TEC Route Lookup)', 'https://www.fly.faa.gov/rmt/data_file/prefroutes_db.csv'),
    ('NOAA GHCNh station list (Weather)',
     'https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh-station-list.csv'),
    ('jsPDF on jsDelivr (Day\'s Flight Schedule PDF)', 'https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js'),
    ('Chart.js on cdnjs (Weather charts)', 'https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js'),
    # 10-Dec-2026: Fly the Route — thru 3D Airspace
    ('FAA ADDS Class airspace layer (Fly the Route)',
     'https://services6.arcgis.com/ssFJjBXIUyZDrSYZ/arcgis/rest/services/Class_Airspace/FeatureServer/0?f=json'),
    ('FAA ADDS Special Use Airspace layer (Fly the Route)',
     'https://services6.arcgis.com/ssFJjBXIUyZDrSYZ/arcgis/rest/services/Special_Use_Airspace/FeatureServer/0?f=json'),
    ('FEMA USA Structures buildings layer (Fly the Route)',
     'https://services2.arcgis.com/FiaPA4ga0iQKduv3/ArcGIS/rest/services/USA_Structures_View/FeatureServer/0?f=json'),
    ('Esri World Imagery tile (Fly the Route, Mexican Airstrips 3-D)',
     'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/10/408/176'),
    ('three.js r128 on jsDelivr (Fly the Route, Mexican Airstrips 3-D)', 'https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js'),
    # 10-Dec-2026: Fly the Route v0.78 reads openAIP's daily Canada files (airspace, airports, navaids) through its own function
    ('openAIP daily export files (Fly the Route, Canada)', 'https://storage.openaip.net/openaip-system-exports/?list-type=2&prefix=ca_asp'),
    # 10-Dec-2026: Mexican Airstrips v1.42 3-D buildings (msbld.js); OpenStreetMap's main API was already in use by osm.js
    ('Microsoft Global ML Building Footprints index (Mexican Airstrips 3-D)', 'https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv'),
]


def get(url, ranged=False, tries=2):
    """Return (status, body text). status 0 = no answer at all."""
    last = (0, '')
    for i in range(tries):
        headers = {'User-Agent': UA}
        if ranged:
            headers['Range'] = 'bytes=0-2047'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as r:
                return r.status, r.read(2_000_000).decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            last = (e.code, '')
        except Exception as e:   # timeout, DNS, TLS
            last = (0, f'{type(e).__name__}: {e}')
        if i + 1 < tries:
            time.sleep(20)
    return last


def get_json(url):
    status, body = get(url)
    try:
        return status, json.loads(body) if status == 200 else None
    except ValueError:
        return status, None


def main(argv):
    today = dt.date.today()
    results = []   # (group, name, ok, detail)

    def add(group, name, ok, detail=''):
        results.append((group, name, ok, detail))

    # 1. app pages
    for key, url in APPS.items():
        status, body = get(url)
        # footer v1.14: its Reference Materials link goes to the Control Panel's /reference PDF
        ok = status == 200 and 'ggp-footer' in body and 'control-panel.netlify.app/reference"' in body
        add('Apps', url.split('//')[1].split('.')[0], ok,
            f'HTTP {status}' + ('' if ok or status != 200 else
                                ', page loaded but the shared footer (v1.14+, Reference Materials PDF link) is missing'))

    # 2. Tally counters (also the history snapshot)
    snapshot = {}
    for key in COUNTERS:
        status, d = get_json(TALLY + key)
        ok = bool(d) and isinstance(d.get('visit'), int) and isinstance(d.get('visitor'), int)
        if ok:
            snapshot[key] = [d['visit'], d['visitor']]
        # the Spanish counters only exist once someone has used Spanish: a 404 there means zero so far, not a fault
        if not ok and status == 404 and key in ('ggp-es', 'ggp-es-picked'):
            snapshot[key] = [0, 0]
            add('Tally counters', key, True, 'not created yet (no Spanish use so far)')
            continue
        add('Tally counters', key, ok, f"{d['visit']} opens, {d['visitor']} visitors" if ok else f'HTTP {status}')

    # 3. the apps' own Netlify functions
    # 27-Nov-2026: Tracking Piston GA Accidents' email-subscriber count (a number only), also kept in the history
    status, d = get_json('https://tracking-piston-ga-accidents.netlify.app/.netlify/functions/api?op=subscribers')
    ok = bool(d) and isinstance(d.get('subscribers'), int)
    if ok:
        snapshot['tga-subs'] = [d['subscribers'], d['subscribers']]
    add('App functions', 'Tracking Piston GA Accidents (api: email subscriber count)', ok,
        f"{d['subscribers']} email subscribers" if ok else f'HTTP {status}')

    status, d = get_json('https://tec-route-lookup.netlify.app/.netlify/functions/tec-lookup?action=destinations&origin=SBA')
    ok = bool(d) and len(d.get('destinations') or []) > 5
    detail = f'HTTP {status}'
    if ok:
        until = (d.get('effectiveUntil') or '')[:10]
        detail = f"{len(d['destinations'])} destinations from SBA, FAA data good until {until}"
        if until and until < today.isoformat():
            ok, detail = False, f'FAA route data expired {until}: open TEC Route Lookup and refresh'
    add('App functions', 'TEC Route Lookup (tec-lookup)', ok, detail)

    status, d = get_json('https://weather-history-probability.netlify.app/.netlify/functions/fetch-station'
                         f'?action=resolve&icao=KSBA&startYear={today.year - 2}&endYear={today.year - 1}')
    cands = (d or {}).get('candidates') or []
    ok = bool(cands and cands[0].get('id'))
    add('App functions', 'Weather (fetch-station, KSBA via NOAA)', ok,
        f"station {cands[0]['id']}" if ok else f'HTTP {status}, no station found')

    status, d = get_json('https://clearance-delivery.netlify.app/.netlify/functions/nasr-freq?action=get')
    meta = (d or {}).get('meta') or {}
    ok = bool(meta.get('airports'))
    detail = f'HTTP {status}, no stored FAA frequency data'
    if ok:
        until = meta.get('until', '')
        detail = f"{meta['airports']} airports, FAA cycle {meta.get('effective')} to {until}"
        if until and until < today.isoformat():
            ok, detail = False, f"FAA frequency cycle ended {until}: press Update FAA data in Clearance Delivery"
    add('App functions', 'Clearance Delivery (nasr-freq)', ok, detail)

    # Airfield KML Builder (14-Nov-2026): AFAC's aerodrome list read from gob.mx, and OpenStreetMap shapes for SBY
    status, d = get_json('https://airfield-kml-builder.netlify.app/.netlify/functions/afac')
    src = (d or {}).get('source') or {}
    ok = bool(d) and (src.get('count') or 0) > 1000 and any(r.get('des') == 'SBY' for r in d.get('records') or [])
    add('App functions', 'Airfield KML Builder (afac: AFAC list from gob.mx)', ok,
        f"{src.get('count')} aerodromes, AFAC edition {src.get('edition')}" if ok else f'HTTP {status}, AFAC list missing or short')
    status, d = get_json('https://airfield-kml-builder.netlify.app/.netlify/functions/osm?lat=26.25852&lon=-112.49787')
    ok = bool(d) and any((e.get('tags') or {}).get('aeroway') == 'runway' for e in d.get('elements') or [])
    add('App functions', 'Airfield KML Builder (osm: OpenStreetMap runway at SBY)', ok,
        f"runway found via {d.get('server')}" if ok else f"HTTP {status}, {(d or {}).get('error') or 'no runway'}")

    # v1.23 Control Panel: /reference re-serves the Reference Materials Google Doc's PDF export inline.
    # A 200 that isn't a PDF means the function fell back to the Doc's /preview page (export failed).
    status, body = get('https://geezer-geek-pilot-control-panel.netlify.app/reference')
    ok = status == 200 and body.startswith('%PDF')
    add('App functions', 'Control Panel (reference: Reference Materials as PDF)', ok,
        'PDF served' if ok else f'HTTP {status}, not a PDF (export failed, fell back to /preview?)')
    # 13-Dec-2026 (Control Panel v1.53, footer v1.21): where-from counts. op=health lists today's opens (reads only).
    status, d = get_json('https://geezer-geek-pilot-control-panel.netlify.app/api/hit?op=health')
    ok = bool(d) and d.get('ok') is True and isinstance(d.get('opensToday'), int)
    add('App functions', 'Control Panel (api/hit: where-from counts)', ok,
        f"{d.get('opensToday')} opens so far on {d.get('today')} (Pacific)" if ok else f"HTTP {status}, {(d or {}).get('error') or 'storage unavailable'}")
    # v1.24: the installed Control Panel app opens it from the main-branch alias (another host, so iOS leaves the app)
    status, body = get('https://main--geezer-geek-pilot-control-panel.netlify.app/reference')
    ok = status == 200 and body.startswith('%PDF')
    add('App functions', 'Control Panel (reference via main-- alias, used by the home-screen app)', ok,
        'PDF served' if ok else f'HTTP {status}, not a PDF')
    # The FAA file that function downloads. (www.faa.gov itself answers 403 to GitHub's servers, so it
    # can't be checked from here; the function reads it from Netlify without trouble.)
    if meta.get('source'):
        status, _ = get(meta['source'], ranged=True)
        add('Outside sources', 'FAA NASR frequency file, current cycle (Clearance Delivery)', status in (200, 206), f'HTTP {status}')

    # 11-Dec-2026: Fly the Route v0.94 reads VFR waypoints (and fixes ADDS lacks) from the FAA's NASR FIX data via its own
    # function, which downloads the cycle's FIX zip once and keeps the table in Netlify Blobs
    status, d = get_json('https://fly-the-route.netlify.app/.netlify/functions/nasrfix?ids=VPLSR')
    ok = bool(d) and any(f.get('id') == 'VPLSR' for f in d.get('fixes') or [])
    add('App functions', 'Fly the Route (nasrfix: VFR waypoint VPLSR from FAA NASR)', ok,
        f"found, cycle {((d or {}).get('cycle') or {}).get('effective')}" if ok else f"HTTP {status}, {(d or {}).get('error') or 'VPLSR not found'}")
    status, m = get_json('https://fly-the-route.netlify.app/.netlify/functions/nasrfix?action=meta')
    src = ((m or {}).get('meta') or {}).get('source')
    if src:
        status, _ = get(src, ranged=True)
        add('Outside sources', 'FAA NASR FIX file, current cycle (Fly the Route)', status in (200, 206), f'HTTP {status}')

    # 12-Dec-2026: Fly the Approach — airport lookup (OurAirports, apt2) and FAA NASR APT (nasrapt, Netlify Blobs)
    status, d = get_json('https://fly-the-approach-at-any-airport.netlify.app/.netlify/functions/apt2?id=KSBA')
    ok = bool(d) and (d.get('airport') or {}).get('ident') == 'KSBA'
    add('App functions', 'Fly the Approach (apt2: KSBA from OurAirports)', ok, 'found' if ok else f"HTTP {status}, {(d or {}).get('error') or 'wrong or no airport'}")
    status, d = get_json('https://fly-the-approach-at-any-airport.netlify.app/.netlify/functions/nasrapt?id=SBA')
    ok = bool(d) and bool(d.get('found'))
    add('App functions', 'Fly the Approach (nasrapt: SBA from FAA NASR APT)', ok,
        f"found, cycle {((d or {}).get('cycle') or {}).get('effective')}" if ok else f"HTTP {status}, {(d or {}).get('error') or 'SBA not found'}")

    # 4. outside sources
    for name, url in UPSTREAMS:
        status, _ = get(url, ranged=True)
        add('Outside sources', name, status in (200, 206), f'HTTP {status}')

    # 5. app lists (25-Dec-2026: Calibrating had been missing from Open Counts' Per day chart since 01-Dec)
    for name, ok, detail in app_lists.check():
        add('App lists', name, ok, detail)

    # report
    failed = [r for r in results if not r[2]]
    lines = [f'**{len(failed)} of {len(results)} checks failed**' if failed else f'**All {len(results)} checks passed**', '']
    for group in dict.fromkeys(r[0] for r in results):
        lines += [f'### {group}', '', '| | Check | Result |', '|---|---|---|']
        lines += [f"| {'✅' if ok else '❌'} | {name} | {detail} |" for g, name, ok, detail in results if g == group]
        lines.append('')
    print('\n'.join(lines))

    # history
    if '--history' in argv:
        path = argv[argv.index('--history') + 1]
        try:
            with open(path) as f:
                hist = json.load(f)
        except (OSError, ValueError):
            hist = {'rows': []}
        hist['about'] = ('Daily Tally readings for the GeezerGeek Pilot apps: c[key] = [opens, visitors], raw Tally '
                         'values (no pre-Tally bases); c["tga-subs"] = [email subscribers, same] for Tracking Piston '
                         'GA Accidents (a level, not a counter). Written by tools/service-check/check.py on the main branch.')
        if snapshot:
            hist['rows'].append({'t': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'c': snapshot})
        with open(path, 'w') as f:
            json.dump(hist, f, separators=(',', ':'))
            f.write('\n')

    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
