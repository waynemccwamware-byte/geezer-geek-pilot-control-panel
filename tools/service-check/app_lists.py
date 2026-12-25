#!/usr/bin/env python3
"""Is every app in every list? (App Conventions §1a "New app checklist", 25-Dec-2026)

An app is named in many separate lists in this repo. Calibrating was left out of one of them (Open Counts' Per day chart)
from 01-Dec to 25-Dec-2026 and nothing noticed. This reads the files as they are, with no copy of the app list
of its own: an app found in any list must be in all of them.

  python3 tools/service-check/app_lists.py     # report; exit 1 if any list is short

Run on every push and pull request (.github/workflows/app-lists.yml) and by the daily service check (check.py).
A list that can't be found any more is a failure too, so a rewrite can't switch a check off quietly.
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
CP = 'geezer-geek-pilot-control-panel'
NOT_APPS = {CP, 'airports-visited', 'data-sources', 'open-counts'}   # the Control Panel and its own pages

HOST = r'https://([a-z0-9-]+)\.netlify\.app'
QUOTED = r"'([a-z0-9]+(?:-[a-z0-9]+)+)'"
KEY = QUOTED + r'\s*:'
ROW = r"\[\s*" + QUOTED + r'\s*,'
SITES = (r'\bSITES = \[', r'\]', QUOTED)

STATS, HOME, NAV = 'site/stats/index.html', 'site/index.html', 'site/ggp-nav.js'
HIT, FOOTER = 'netlify/functions/hit.mjs', 'tools/ggp-footer/ggp_footer.py'
# (what it is, file, start of the list, end of the list, how an app is written in it)
LISTS = [
    ('Control Panel cards', HOME, None, None, r'class="app-cell" href="' + HOST),
    ('Control Panel full-screen links (FULL)', HOME, r'const FULL = \{', r'\n\s*\};', "'" + HOST),
    ('Control Panel language links (SITES)', HOME, *SITES),
    ('All Apps nav order (APPS)', NAV, r'var APPS = \[', r'\n\s*\];', ROW),
    ('All Apps nav full-screen paths (PATHS)', NAV, r'var PATHS = \{', r'\n\s*\};', KEY),
    ('Full-screen redirects', 'netlify.toml', None, None, r'to = "' + HOST + r'/:splat"'),
    ('Open Counts: Opened and Visitors', STATS, r'const APPS = \[\s*\n\s*\{', r'\n\s*\];', r"\bkey: " + QUOTED),
    ('Open Counts: Per day', STATS, r'const APPS = \[[^\n]*\n\s*\[', r'\n\s*\];', r"(?m)^\s*\[?" + QUOTED + r'\s*,'),
    ('Open Counts: Where from (NAMES)', STATS, r'const NAMES = \{', r'\n\s*\};', KEY),
    ('Open Counts language links (SITES)', STATS, *SITES),
    ('Airports Visited language links (SITES)', 'site/airports/index.html', *SITES),
    ('Data sources language links (SITES)', 'site/data-sources/index.html', *SITES),
    ('Where-from counter (APPS)', HIT, r'const APPS = \[', r'\];', QUOTED),
    ('Where-from counter, full screen (FULL_SCREEN)', HIT, r'const FULL_SCREEN = \[', r'\];', QUOTED),
    ('Footer master (APPS)', FOOTER, r'\nAPPS = \{', r'\n\}', r"(?m)^\s*" + QUOTED + r': dict\('),
    ('Footer master language links (SITES)', FOOTER, *SITES),
    ('Daily service check (APPS)', 'tools/service-check/check.py', r'\nAPPS = \{', r'\n\}', r"(?m)^\s*" + KEY),
]


def read_list(path, start, end, item):
    """The apps in one list, in order. None if the list can't be found."""
    try:
        with open(os.path.join(ROOT, path), encoding='utf-8') as f:
            text = f.read()
    except OSError:
        return None
    if start:
        a = re.search(start, text)
        if not a:
            return None
        # keep the last line the start pattern matched: it can hold the list's first app
        text = text[a.start():]
        head = a.end() - a.start()
        b = re.compile(end).search(text, head)
        if not b:
            return None
        text = text[:b.start()]
    found = [k for k in re.findall(item, text) if k not in NOT_APPS]
    return list(dict.fromkeys(found)) or None


def check():
    """[(list name, ok, detail)]"""
    lists = [(name, path, read_list(path, *how)) for name, path, *how in LISTS]
    everyone = list(dict.fromkeys(k for _, _, got in lists for k in got or []))
    out = []
    for name, path, got in lists:
        if got is None:
            out.append((name, False, f'list not found in {path}: update tools/service-check/app_lists.py'))
            continue
        missing = [k for k in everyone if k not in got]
        out.append((name, not missing, f"MISSING {', '.join(missing)} (in {path})" if missing else f'{len(got)} apps'))
    cards, nav = lists[0][2], next(got for name, _, got in lists if name.startswith('All Apps nav order'))
    if cards and nav and set(cards) == set(nav):
        out.append(('Nav arrows follow the card order', cards == nav,
                    'same order' if cards == nav else f'cards: {", ".join(cards)}; nav: {", ".join(nav)}'))
    return out


if __name__ == '__main__':
    rows = check()
    bad = [r for r in rows if not r[1]]
    print(f'{len(bad)} of {len(rows)} app lists need fixing' if bad else f'All {len(rows)} app-list checks passed')
    for name, ok, detail in rows:
        print(f"{'ok  ' if ok else 'FAIL'}  {name}: {detail}")
    sys.exit(1 if bad else 0)
