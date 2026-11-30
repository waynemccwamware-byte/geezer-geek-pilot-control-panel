#!/usr/bin/env python3
"""Airports Visited — refresh site/airports/index.html from ForeFlight logbook pages.

Run from the Control Panel repo root:

  python3 tools/airports/refresh.py PAGE.json [PAGE.json ...] [--oa airports.csv] [--full] [--hours-full] [--dry-run]

PAGE.json  one or more list_logbook_entries results from the ForeFlight connector, saved as-is
           (the JSON with "entries" and "airports"). A monthly run fetches entries from
           (last_run - 60 days) to today; entries already counted are skipped by logbook_entry_id.
--oa       OurAirports airports.csv (github.com/davidmegginson/ourairports-data). Needed only when a
           page has an airport that neither ForeFlight nor airports.json already knows.
--full     rebuild the airport list from the pages alone (pass every page of the logbook).
--hours-full  rebuild hours.json (hours by aircraft type) from the pages alone (pass every logbook page);
           the airport list is still updated incrementally as usual.
--dry-run  report only; write nothing.

Files (all in tools/airports/, not published):
  airports.json  [id, name, city, region, country, lat, lon, first-visit year, flights, route-only]
  state.json     last_run (date of the last refresh) and window_ids (entry IDs already counted that
                 fall in the look-back window). No flight dates are stored: the repo is public and
                 the page shows years only (Wayne's decision, 29-Oct-2026).
  hours.json     {"h": {type: {year: total hours}}, "apt": {airport id: [types flown there]}} for the
                 "Hours by aircraft type" chart (added 29-Nov-2026). Same entries counted as the map, plus
                 entries with no route; types are grouped into families (all 172s = C172, T182 = C182, ...).
  geo.json       Natural Earth base map (world-atlas 2.0.2 countries-50m + us-atlas 3.0.1 states-10m)
  template.html  the page; __AIR__, __HRS__, __GEO__, __SPAN__, __SNAP__ are filled in here.

Limits: an entry edited or deleted after it was counted is not re-counted; an entry back-dated more
than 60 days before the previous run is missed. Run --full with every logbook page to start clean.
"""
import csv, collections, datetime, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PAGE = REPO / 'site' / 'airports' / 'index.html'
LOOKBACK_DAYS = 60

# ---- rules (Wayne, 29-Oct-2026) ----
SIM_TAILS = {'REDBIRD FMX ABOVE ALL', "ROMAN'S"}      # simulator / AATD sessions, left out
SKIP_RX = re.compile(r'x.?plane|track ?log', re.I)    # X-Plane and track-log entries, left out
# airports ForeFlight's logbook lookup lacks; values from the connector's get_airport (29-Oct-2026)
EXTRA = {
 'XSBY': ['Scorpion Bay Airport', 'San Juanico', 'Baja California Sur', 'Mexico', 26.258347, -112.498272],
 'XFTE': ['El Fuerte', '', 'Sinaloa', 'Mexico', 26.398199, -108.612000],
 'MX0016': ['Bahía Tortugas Airfield', 'Bahía Tortugas', 'Baja California Sur', 'Mexico', 27.706336, -114.912922],
 'MX0375': ['Guachochi', 'Guachochi', 'Chihuahua', 'Mexico', 26.842652, -107.061353],
 # get_airport 30-Oct-2026, per Wayne: PASO in the Alaska entries is Seldovia; KDMG was meant as KDMN
 'PASO': ['Seldovia', 'Seldovia', 'Alaska', 'United States', 59.443906, -151.705042],
 'KDMN': ['Deming Municipal', 'Deming', 'New Mexico', 'United States', 32.262389, -107.719000],
}
ALIAS = {'ABREOJOS': 'MX-AJS', 'LAGUNA': 'MX-0007', 'XSQA': 'MX-1384'}   # logged token -> OurAirports ident
RENAME = {'TORTUGAS': 'MX0016', 'MMXL': 'MMML', 'KDMG': 'KDMN', 'U77': 'KSPK', 'RRTS': 'KRTS'}   # per Wayne 29/30-Oct-2026                          # logged token -> ID to count it under
NAME = {'LAGUNA': 'Laguna San Ignacio Airstrip'}                          # display name override

# ---- aircraft type families for the hours chart (Wayne, 29-Nov-2026: total time; combine subtypes) ----
# ICAO type designator (from the connector's aircraft_info) -> family key
FAM = {'T182': 'C182', 'C72R': 'C172', 'S22T': 'SR22', 'P28A': 'PA28', 'P28B': 'PA28', 'P28R': 'PA28',
       'P32R': 'PA32', 'C152': 'C150', 'PA22': 'PA20', 'AA5B': 'AA5'}
# tails the connector gives no aircraft_info for (type from the entry's make/model, 29-Nov-2026)
TAILTYPE = {'N211WP': 'DA40', 'N9317': 'C182', 'N7266S': 'C182', 'N3444U': 'C182', 'N7306Q': 'C182',
            'N451RK': 'SR22', 'N615CM': 'SR22', 'N213RJ': 'SR22', 'N788MG': 'SR22', 'N789KS': 'SLG4',
            'N664JH': 'SR20', 'N801RT': 'SR20', 'N7499A': 'C172', 'N7593X': 'C172', 'N5913D': 'C150',
            'N355AA': 'C150', 'N7949K': 'BE35', 'N66EE': 'BE33', 'N1562B': 'BE33', 'N3824R': 'BE24',
            'N1835B': 'BE55', 'N300DL': 'PA32', 'N7347D': 'PA20', 'PN277PC': 'PC12', 'N241DG': 'PA46',
            'N799US': 'ZODIAC', 'N19UA': 'UF10'}
TYPE_LABEL = {'DA40': 'Diamond DA40', 'C182': 'Cessna 182', 'C162': 'Cessna 162 Skycatcher', 'SR22': 'Cirrus SR22',
              'AA5': 'Grumman Tiger', 'SLG4': 'Sling TSi', 'C172': 'Cessna 172', 'PA28': 'Piper Cherokee',
              'SR20': 'Cirrus SR20', 'PA32': 'Piper PA-32 (Six, Saratoga)', 'BE36': 'Beech Bonanza 36',
              'BE33': 'Beech Bonanza 33', 'BE35': 'Beech Bonanza 35', 'C205': 'Cessna 205', 'BE24': 'Beech Sierra',
              'DA50': 'Diamond DA50', 'C150': 'Cessna 150/152', 'FDCT': 'Flight Design CT', 'RV9': "Van's RV-9",
              'BE55': 'Beech Baron', 'PA20': 'Piper Pacer', 'PC12': 'Pilatus PC-12', 'PA46': 'Piper Malibu',
              'ZODIAC': 'Zodiac Sky Jeep', 'UF10': 'Urban Air Samba'}


CC = {'US': 'United States', 'MX': 'Mexico', 'CA': 'Canada', 'PA': 'Panama', 'NI': 'Nicaragua', 'BS': 'Bahamas',
      'TC': 'Turks and Caicos', 'DO': 'Dominican Republic', 'GT': 'Guatemala', 'BZ': 'Belize', 'HN': 'Honduras',
      'CR': 'Costa Rica', 'SV': 'El Salvador', 'CU': 'Cuba', 'CO': 'Colombia', 'JM': 'Jamaica'}
US = dict(AL='Alabama', AK='Alaska', AZ='Arizona', AR='Arkansas', CA='California', CO='Colorado', CT='Connecticut',
          DE='Delaware', FL='Florida', GA='Georgia', HI='Hawaii', ID='Idaho', IL='Illinois', IN='Indiana', IA='Iowa',
          KS='Kansas', KY='Kentucky', LA='Louisiana', ME='Maine', MD='Maryland', MA='Massachusetts', MI='Michigan',
          MN='Minnesota', MS='Mississippi', MO='Missouri', MT='Montana', NE='Nebraska', NV='Nevada', NH='New Hampshire',
          NJ='New Jersey', NM='New Mexico', NY='New York', NC='North Carolina', ND='North Dakota', OH='Ohio',
          OK='Oklahoma', OR='Oregon', PA='Pennsylvania', RI='Rhode Island', SC='South Carolina', SD='South Dakota',
          TN='Tennessee', TX='Texas', UT='Utah', VT='Vermont', VA='Virginia', WA='Washington', WV='West Virginia',
          WI='Wisconsin', WY='Wyoming', DC='District of Columbia')
MXR = dict(AGU='Aguascalientes', BCN='Baja California', BCS='Baja California Sur', CAM='Campeche', CHP='Chiapas',
           CHH='Chihuahua', COA='Coahuila', COL='Colima', DUR='Durango', GUA='Guanajuato', GRO='Guerrero',
           HID='Hidalgo', JAL='Jalisco', MEX='México', MIC='Michoacán', MOR='Morelos', NAY='Nayarit',
           NLE='Nuevo León', OAX='Oaxaca', PUE='Puebla', QUE='Querétaro', ROO='Quintana Roo', SLP='San Luis Potosí',
           SIN='Sinaloa', SON='Sonora', TAB='Tabasco', TAM='Tamaulipas', TLA='Tlaxcala', VER='Veracruz',
           YUC='Yucatán', ZAC='Zacatecas', CMX='Ciudad de México')
OTHER = {('Bahamas', 'EX'): 'Exuma', ('Nicaragua', 'RI'): 'Rivas', ('Panama', '1'): 'Bocas del Toro',
         ('Panama', '8'): 'Panamá', ('Dominican Republic', '18'): 'Puerto Plata', ('Turks and Caicos', 'SC'): ''}


def region(ctry, rg):
    if ctry == 'United States' and rg in US: return US[rg]
    if ctry == 'Mexico' and rg in MXR: return MXR[rg]
    return OTHER.get((ctry, rg), rg)


def toks(s):
    s = re.sub(r'\([^)]*\)', '', (s or '').upper())
    s = re.sub(r'\b([A-Z]{2})-(\d{3,4})\b', r'\1_\2', s)   # keep OurAirports idents like MX-1804 whole (22-Nov-2026)
    return [x.replace('_', '-') for x in re.split(r'[\s,\-\.]+', s) if x]


def load_oa(path):
    OA, alt = {}, collections.defaultdict(list)
    if not path: return OA, alt
    for r in csv.DictReader(open(path, encoding='utf-8')):
        if r['type'] in ('heliport', 'balloonport'): continue
        rec = [r['name'], r['municipality'], r['iso_region'].split('-', 1)[-1], CC.get(r['iso_country'], r['iso_country']),
               float(r['latitude_deg']), float(r['longitude_deg'])]
        OA[r['ident']] = rec
        for k in ('icao_code', 'gps_code', 'local_code'):
            if r[k]: alt[r[k]].append((r['iso_country'], rec))
    return OA, alt


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    full = '--full' in argv; dry = '--dry-run' in argv; hours_full = '--hours-full' in argv
    oa_path = None
    if '--oa' in argv:
        oa_path = argv[argv.index('--oa') + 1]; args.remove(oa_path)
    if not args: print(__doc__); return 2

    entries, A, tinfo = [], {}, {}
    for p in args:
        d = json.load(open(p, encoding='utf-8'))
        entries += d.get('entries', [])
        for k, v in (d.get('aircraft_info') or {}).items():
            if v.get('type_designator'): tinfo[k] = v['type_designator']
        for k, v in (d.get('airports') or {}).items():
            A[k] = [v.get('name'), v.get('city'), v.get('state'), v.get('country'), v.get('latitude'), v.get('longitude')]
    A.update(EXTRA)

    state = json.load(open(HERE / 'state.json')) if (HERE / 'state.json').exists() and not full else {'window_ids': []}
    seen_ids = set(state.get('window_ids', []))
    # entries before the look-back window were counted by earlier runs (their IDs are no longer kept)
    win_start = '' if full or 'last_run' not in state else (
        datetime.date.fromisoformat(state['last_run']) - datetime.timedelta(days=LOOKBACK_DAYS)).isoformat()
    known = {} if full else {a[0]: a for a in json.load(open(HERE / 'airports.json', encoding='utf-8'))}
    OA, OAalt = load_oa(oa_path)

    def oa(t):
        if t in ALIAS: return OA.get(ALIAS[t])
        if re.fullmatch(r'[A-Z]{4}', t) and t[0] not in 'KM': return None   # e.g. PASO is a fix, not Seldovia AK
        if t in OA: return OA[t]
        c = OAalt.get(t, []); near = [x for k, x in c if k in ('US', 'MX', 'CA')]
        return (near or [x for k, x in c] or [None])[0]

    def resolve(t, endpt):
        if '/' in t: return None, 'radial/DME'
        if re.fullmatch(r'[VJTQ]\d+', t): return None, 'airway'
        if t in A: return A[t], 'ff'
        if t in known: return 'known', 'known'
        if not endpt and re.fullmatch(r'[A-Z]{3}', t): return None, 'navaid'
        if not endpt and re.fullmatch(r'[A-Z]{5}', t) and not t.startswith(('K', 'M')): return None, 'fix'
        if not OA: return None, 'needs OurAirports (--oa)'
        r = oa(t); return (r, 'oa') if r else (None, 'unresolved')

    hp = HERE / 'hours.json'
    H = {'h': {}, 'apt': {}} if hours_full or not hp.exists() else json.load(open(hp, encoding='utf-8'))
    new_types = set()

    def family(ac):
        tail = (ac.get('tail_number') or '').upper()
        t = TAILTYPE.get(tail) or tinfo.get(tail) or tinfo.get(ac.get('tail_number'))
        if not t:
            new_types.add(f"{tail} ({ac.get('make_model') or '?'}) -> filed as OTHER"); return 'OTHER'
        f = FAM.get(t, t)
        if f not in TYPE_LABEL: new_types.add(f"{f} ({ac.get('make_model') or '?'}, {tail}) -> needs a label")
        return f

    def why_skip(e):
        ac = e.get('aircraft') or {}
        blob = ' '.join([e.get('remarks') or '', ac.get('tail_number') or '', ac.get('make_model') or '', str(e.get('tags', ''))])
        return ('simulator' if ac.get('tail_number') in SIM_TAILS else 'no route' if 'route' not in e
                else 'no flight time' if not e.get('total_hours') else 'not approved' if e.get('status') != 'approved'
                else 'X-Plane/track log' if SKIP_RX.search(blob) else None)

    def add_hours(e):
        f = family(e.get('aircraft') or {}); y = e['date'][:4]
        row = H['h'].setdefault(f, {}); row[y] = round(row.get(y, 0) + e['total_hours'], 1)
        return f

    hrs_added = 0.0
    if hours_full:   # rebuild hours from every page passed; airports below still go incrementally
        for e in entries:
            w = why_skip(e)
            if w is None or (w == 'no route' and e.get('total_hours') and e.get('status') == 'approved'
                             and (e.get('aircraft') or {}).get('tail_number') not in SIM_TAILS):
                f = add_hours(e); hrs_added += e['total_hours']
                r = e.get('route') or {}
                for t in [r.get('from', ''), r.get('to', '')] + toks(r.get('elements', '')):
                    t = RENAME.get(t.strip().upper(), t.strip().upper())
                    if t: H['apt'][t] = sorted(set(H['apt'].get(t, [])) | {f})

    counted, skipped, unresolved, new_ids = 0, collections.Counter(), collections.defaultdict(set), []
    vis = {}   # id -> {'rec','yr','n','end'} for airports touched by this run
    for e in entries:
        eid = e.get('logbook_entry_id'); ac = e.get('aircraft') or {}
        if eid in seen_ids or (e.get('date') or '') < win_start: skipped['already counted'] += 1; continue
        why = why_skip(e)
        new_ids.append(eid)
        fam = None
        if not hours_full and e.get('total_hours') and e.get('status') == 'approved' and why in (None, 'no route') \
                and ac.get('tail_number') not in SIM_TAILS:
            fam = add_hours(e); hrs_added += e['total_hours']
        if why: skipped[why] += 1; continue
        counted += 1
        r = e['route']; date = e['date']; yr = int(date[:4])
        here = set()
        for t, endpt in [(r.get('from', ''), 1), (r.get('to', ''), 1)] + [(x, 0) for x in toks(r.get('elements', ''))]:
            t = RENAME.get(t.strip().upper(), t.strip().upper())
            if not t: continue
            rec, how = resolve(t, endpt)
            if rec is None: unresolved[how].add(f'{t} ({date[:4]})'); continue
            if t in here: continue
            here.add(t)
            if fam: H['apt'][t] = sorted(set(H['apt'].get(t, [])) | {fam})
            if rec != 'known' and t in NAME: rec = [NAME[t]] + list(rec[1:])
            v = vis.setdefault(t, {'rec': rec, 'yr': yr, 'n': 0, 'end': 0})
            v['yr'] = min(v['yr'], yr); v['n'] += 1; v['end'] += endpt

    added, bumped = [], []
    out = dict(known)
    for t, v in vis.items():
        if t in out:
            a = list(out[t]); old_yr = a[7]
            a[7] = min(a[7], v['yr']); a[8] += v['n']; a[9] = 0 if (v['end'] or not a[9]) else 1
            out[t] = a; bumped.append(f"{t} (+{v['n']}{', first visit now %d' % a[7] if a[7] != old_yr else ''})")
        else:
            rec = v['rec']
            if rec == 'known': continue
            ctry = rec[3] or ''
            out[t] = [t, rec[0], rec[1] or '', region(ctry, rec[2] or ''), ctry, round(rec[4], 5), round(rec[5], 5),
                      v['yr'], v['n'], 0 if v['end'] else 1]
            added.append(f"{t} {rec[0]} ({v['yr']})")

    rows = sorted(out.values(), key=lambda a: (a[7], a[0]))
    today = datetime.date.today()
    print(f'entries read {len(entries)}; flights counted {counted}; skipped {dict(skipped)}')
    print(f'airports now {len(rows)} (added {len(added)})')
    for a in added: print('  NEW', a)
    for b in bumped: print('  +', b)
    for how, ts in unresolved.items():
        if how not in ('navaid', 'fix', 'airway', 'radial/DME'): print(f'  NOT ON MAP ({how}):', ', '.join(sorted(ts)))
    tot = {f: round(sum(v.values()), 1) for f, v in H['h'].items()}
    print(f'hours added {hrs_added:.1f}; total {sum(tot.values()):.1f} in {len(tot)} types; '
          + ', '.join(f'{f} {h}' for f, h in sorted(tot.items(), key=lambda x: -x[1])[:6]))
    for n in sorted(new_types): print('  NEW TYPE', n)
    if dry: print('dry run: nothing written'); return 0

    json.dump(rows, open(HERE / 'airports.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    cutoff = (today - datetime.timedelta(days=LOOKBACK_DAYS + 31)).isoformat()   # keep IDs the next window can see
    window = sorted(set(state.get('window_ids', [])) | set(new_ids)) if not full else sorted(set(new_ids))
    dates = {e.get('logbook_entry_id'): e.get('date', '') for e in entries}
    window = [i for i in window if dates.get(i, '') >= cutoff]
    H['apt'] = {t: sorted(v) for t, v in H['apt'].items() if t in out}
    json.dump(H, open(hp, 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True)
    json.dump({'last_run': today.isoformat(), 'window_ids': window}, open(HERE / 'state.json', 'w'), indent=0)

    t = (HERE / 'template.html').read_text(encoding='utf-8')
    air = [a[:9] for a in rows]
    snap = today.strftime('%d-%b-%Y')
    order = sorted(H['h'], key=lambda f: -sum(H['h'][f].values()))
    hrs = {'t': [[f, TYPE_LABEL.get(f, 'Other types' if f == 'OTHER' else f)] for f in order], 'h': H['h'], 'apt': H['apt']}
    t = (t.replace('__AIR__', json.dumps(air, ensure_ascii=False, separators=(',', ':')))
          .replace('__HRS__', json.dumps(hrs, ensure_ascii=False, separators=(',', ':')))
          .replace('__GEO__', (HERE / 'geo.json').read_text(encoding='utf-8'))
          .replace('__SPAN__', f"{min(a[7] for a in air)}–{max(a[7] for a in air)}").replace('__SNAP__', snap))
    # keep the shared footer blocks the live page already has (written by tools/ggp-footer)
    live = PAGE.read_text(encoding='utf-8')
    for tag in ('GGP-FOOTER-CSS', 'GGP-FOOTER', 'GGP-FOOTER-JS'):
        rx = re.compile(r'<!-- %s START.*?<!-- %s END -->' % (tag, tag), re.S)
        m = rx.search(live)
        if m: t = rx.sub(lambda _: m.group(0), t, count=1)
    PAGE.write_text(t, encoding='utf-8')
    print(f'wrote {PAGE.relative_to(REPO)} (snapshot {snap})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
