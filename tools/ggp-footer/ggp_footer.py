#!/usr/bin/env python3
"""GeezerGeek Pilot shared footer — master copy (App Conventions §5, §6a, §6b).

Every GeezerGeek Pilot app carries three marker-delimited blocks written by this script:

  <!-- GGP-FOOTER-CSS START ... -->  ...  <!-- GGP-FOOTER-CSS END -->   just before </head>
  <!-- GGP-FOOTER START ... -->      ...  <!-- GGP-FOOTER END -->       where the footer sits
  <!-- GGP-FOOTER-JS START ... -->   ...  <!-- GGP-FOOTER-JS END -->    just before </body>

Edit the templates below (never the copies inside the apps), bump VERSION, then run:

  python3 ggp_footer.py /path/to/folder-holding-all-app-repos           # rewrite the blocks
  python3 ggp_footer.py /path/to/folder-holding-all-app-repos --check   # report drift only

Each app repo must be cloned side by side under that folder, named as on GitHub.
The script only replaces text between existing markers; adding the markers to a new app is a
one-time manual step (see README.md).
"""
import re
import sys
from pathlib import Path

VERSION = 'v1.22 · 20-Dec-2026'

CONTROL_PANEL_URL = 'https://geezer-geek-pilot-control-panel.netlify.app/'
# v1.14: the Control Panel's /reference function serves the Reference Materials Doc as an inline PDF
# (print layout, light pages, stays out of the Google Docs app on iPhone) — Wayne, 13-Nov-2026
REFERENCE_URL = CONTROL_PANEL_URL + 'reference'
YOUTUBE_URL = 'https://youtube.com/@GeezerGeekPilot'
AIRPORTS_URL = CONTROL_PANEL_URL + 'airports/'   # Wayne's airports-visited map (v1.2)
# v1.22 (20-Dec-2026, Wayne): "Data sources" in the credit line, after Reference Materials: the Control Panel page listing where the
# 3-D apps get their terrain, imagery, buildings, obstacles, trees, airports, airspace and approaches
DATA_URL = CONTROL_PANEL_URL + 'data-sources/'
# v1.6: feedback opens the user's email app (mailto) addressed to Wayne; the address is assembled in the
# script, not written in the page, to keep it away from address scrapers. (v1.5's Netlify form retired.)
FEEDBACK_USER, FEEDBACK_DOMAIN = 'waynemcc', 'wamware.com'
# v1.9: YouTube playlist of app intro videos (Wayne, 08-Nov-2026; playlist "GeezerGeek Pilot Apps", 4 videos when checked)
VIDEOS_URL = 'https://www.youtube.com/playlist?list=PLZEU99ONr5bE'
VIDEOS_LABEL = 'YouTube intros to the apps'
FEEDBACK_LABEL = 'Feedback to GeezerGeek Pilot'   # v1.7: matches the Control Panel button
# v1.17 (02-Dec-2026): app-to-app nav  ‹ All Apps ›  at the top left of every app (App Conventions §4a, Wayne).
# The nav's code and the app order live in ONE file served by the Control Panel (site/ggp-nav.js); this script only
# adds the <script> tag to the JS block. Each app also needs <nav id="ggpNav" class="ggp-nav" …></nav> in its header
# (placed by hand, since every header differs); --check reports an app that lacks it.
NAV_URL = CONTROL_PANEL_URL + 'ggp-nav.js'
NAV_TAG = f'<script src="{NAV_URL}" defer></script>'

SHARE_LABEL = 'Share GeezerGeek Pilot Apps with pilot friends'
SHARE_TITLE = 'GeezerGeek Pilot Apps'
SHARE_TEXT = 'Planning, weather, ATC-practice and safety tools for GA pilots, from GeezerGeek Pilot.'

# v1.15 (25-Nov-2026): English/Español. The head block carries the shared language core (window.ggpLang, App Conventions
# "Language"): ?lang=en|es in the address wins and is saved on the device; else the saved choice; else on a phone or
# tablet the device's language (Spanish if it starts with es), and English on a computer. Each app is its own site,
# so its storage is its own: while a choice is saved, links to the suite's other sites carry ?lang= so it follows the
# user. Pages with es=True in APPS have a Spanish UI (html lang becomes es-MX); on the rest only the footer turns Spanish.
# Switching language saves and reloads the page. Spanish is Mexican Spanish (tú), dates stay dd-mmm-yyyy (25-nov-2026).
SITES = ['geezer-geek-pilot-control-panel', 'weather-history-probability', 'digital-autopilots-quiz', 'tec-route-lookup',
         'atc-chair-fly-trainer', 'days-flight-schedule', 'fuel-to-add', 'clearance-delivery', 'piston-ga-stats',
         'claude-foreflight-primer', 'airfield-kml-builder', 'emergency-airstrips-mexico',
         'tracking-piston-ga-accidents', 'calibrating-plan-to-actual', 'fly-the-route',
         'fly-the-approach-at-any-airport']   # <name>.netlify.app (v1.16: + tracking-piston-ga-accidents; v1.21: + Calibrating
                                              # and the two Fly apps, so the author's "don't count me" mark reaches them too)
ES = {
    'back': '&larr; Volver a las apps de GeezerGeek Pilot',
    'airports': 'aeropuertos visitados',
    'reference': 'Material de referencia',
    'data': 'Fuentes de datos',
    'share': 'Comparte las apps de GeezerGeek Pilot con amigos pilotos',
    'feedback': 'Comentarios a GeezerGeek Pilot',
    'videos': 'Videos de introducción en YouTube (en inglés)',
    'share_text': 'Herramientas de planeación, meteorología, práctica de ATC y seguridad para pilotos de aviación general, de GeezerGeek Pilot.',
}
INSTALL_ES = {'Add this app to Home Screen': 'Agrega esta app a tu pantalla de inicio',
              'Add this app to Home Screen/Desktop': 'Agrega esta app a tu pantalla de inicio o escritorio',
              'Install this app': 'Instala esta app'}

SHARE_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/>'
              '<circle cx="18" cy="19" r="3"/><line x1="8.6" y1="10.5" x2="15.4" y2="6.5"/>'
              '<line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/></svg>')
FEEDBACK_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                 'stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>')
VIDEOS_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
               'stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="4"/>'
               '<polygon points="10 9 15 12 10 15" fill="currentColor"/></svg>')
INSTALL_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v13"/><polyline points="7 8 12 3 17 8"/>'
                '<path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>')

# Per-app settings. back: show the back link. count: show the open counter (Control Panel only;
# the apps keep counting silently in their own scripts). extras: app-specific links shown under the
# back link. install: (button id, label) for an app that has its own install code.
# repo: the repo folder, when the key is not the repo name (a second page in one repo).
# feedback: show the Send feedback pill (default True); it opens an email to Wayne naming the app (label).
# videos: show the YouTube intros pill (default True; off on the Control Panel, which has its own button).
# label: the app's name as it should appear in the feedback email's subject.
# es: the page has a Spanish UI (v1.15); without it only the footer follows a Spanish choice.
# nav: load the shared ‹ All Apps › nav (default True; off for the Control Panel and pages that are not apps), v1.17.
# fab: show the floating Feedback button at the bottom right (default True; off for pages that are not apps), v1.18.
# zoom90: on computers draw the whole page at 90%, as the browser's own Cmd-minus would (Wayne, 21-Dec-2026, after the
#   Control Panel v1.60 did it in its own CSS). Default False: an app is switched on when it is next worked on, after its
#   maps, 3-D, charts and anything placed from getBoundingClientRect / pointer positions are checked in Chrome and Safari
#   (Safari may report rects without CSS zoom; divide by the measured ratio rect.width / offsetWidth, as the Control
#   Panel's Jump to app menu does). Adding the flag changes only that app's head block; no VERSION bump needed.
# all_count: also hit the shared Tally counter wamware/ggp-all (default True), whose `visitor` is unique visitors
#   across every app (v1.12, Wayne 10-Nov-2026). Off for pages that are not apps (the stats page, the airports map).
APPS = {
    # count_base: estimated opens before the Tally counter started (20-Oct-2026); added to the shown number.
    'geezer-geek-pilot-control-panel': dict(file='site/index.html', back=False, count=True, count_base=300, count_href='stats/', es=True, nav=False,
                                            feedback=False, videos=False, label='GeezerGeek Pilot Apps',   # has its own feedback button under the purpose line
                                            install=('installBtn', 'Add this app to Home Screen')),
    'weather-history-probability': dict(file='site/index.html', label='Weather History and Probability'),
    'digital-autopilots-quiz': dict(file='site/index.html', label='Know the Score(board)? – a Quiz'),
    'tec-route-lookup': dict(file='public/index.html', label='TEC Route Lookup',
                             install=('installBtnFooter', 'Add this app to Home Screen/Desktop')),
    'atc-chair-fly-trainer': dict(file='site/index.html', label='ATC Chair-Fly Trainer', extras=[
        ('Write-up on Simple Chair-Flying Exercise for Listen, Set, Read Back',
         'https://docs.google.com/document/d/1DKgs6nKMK6VDG0y59rxrQ6QCxwCi_waNuai61etXfFM/preview')]),
    'days-flight-schedule': dict(file='site/index.html', label="Day's Flight Schedule"),   # v1.19: no install pill (not installable since V7.4, App Conventions §8)
    'fuel-to-add': dict(file='site/index.html', label='How Much Fuel to Add?'),
    'clearance-delivery': dict(file='site/index.html', label='Clearance Delivery Trainer'),
    'piston-ga-stats': dict(file='site/index.html', label='GA Accident Stats'),
    'claude-foreflight-primer': dict(file='site/index.html', label='Claude + ForeFlight Primer'),
    # 14-Nov-2026: new app (on the Control Panel from v1.25)
    'airfield-kml-builder': dict(file='site/index.html', label='Mexican Airstrips for your EFB and Sim', es=True),
    # 23-Nov-2026: companion to Mexican Airstrips (Control Panel v1.32, Time, Route & Fuel Planning)
    'emergency-airstrips-mexico': dict(file='site/index.html', label='Planning Emergency Airstrips in Mexico', es=True),
    # 25-Nov-2026: new app, on the Control Panel from v1.40 in Safety Stats
    'tracking-piston-ga-accidents': dict(file='site/index.html', label='Tracking Piston GA Accidents'),
    # 01-Dec-2026: new app, on the Control Panel from v1.41 in Weather, Avionics & Your EFB (not in SITES yet: English only)
    'calibrating-plan-to-actual': dict(file='site/index.html', label='Calibrating your Plan to Actual Flight Data'),
    # 10-Dec-2026: new app, on the Control Panel from v1.49 in Time, Route & Fuel Planning (English only, not in SITES)
    'fly-the-route': dict(file='site/index.html', label='Fly the Route — thru 3D Airspace'),
    # 12-Dec-2026: new app (Control Panel v1.51, New group). Footer v1.21 adds it to the master (it carried a v1.20 copy).
    'fly-the-approach-at-any-airport': dict(file='site/index.html', label='Fly the Approach — at any Airport', es=True),
    'airports-visited': dict(repo='geezer-geek-pilot-control-panel', file='site/airports/index.html', label='Airports Visited',
                             credit_link=False, all_count=False, nav=False, fab=False),   # the page the credit links to
    # v1.4: open-counts page, linked from the Control Panel's "Opened N times" (Wayne, 02-Nov-2026)
    # v1.22: the data-sources page the credit links to (not an app)
    'data-sources': dict(repo='geezer-geek-pilot-control-panel', file='site/data-sources/index.html', label='Data Sources', all_count=False, nav=False, fab=False),
    'open-counts': dict(repo='geezer-geek-pilot-control-panel', file='site/stats/index.html', label='App Open Counts', all_count=False, fab=False),   # nav: All Apps button only (data-ggp-nav="home", 21-Dec-2026)
}

# v1.21 (Wayne, 13-Dec-2026): count only real visits. Runs first thing in the head block, before any app script, and sets
# window.ggpCount = {ok, why}. Not counted: a page off its production site (deploy/branch previews have "--" in the host
# name; local copies, file:// and other hosts), a browser driven by automation (navigator.webdriver: Playwright, Selenium,
# the headless checks Claude runs while building), and a browser its owner has marked with ?ggp-me=1 (undo with ?ggp-me=0;
# kept per app, since each app is its own site, but carried on links between the apps: once a browser is marked, every link
# to another app in the suite, the ‹ All Apps › nav included, adds ?ggp-me=1, so the app it opens marks itself too. The
# Open Counts page has a tickbox for it on the Control Panel's site. The ?ggp-me= in the address is then taken out of the
# address bar, so a copied address doesn't pass the mark on). On those pages every Tally POST (each app's own counter, ggp-all, ggp-es)
# is turned into a GET, which only reads, so nothing is added and any shown count still appears; and the footer sends no
# where-from ping. One shim here instead of an edit in each app's own counter code.
COUNT_GUARD = r'''
(function () {
  if (window.ggpCount) return;
  var h = location.hostname, why = '';
  try {
    var me = new URLSearchParams(location.search).get('ggp-me');
    if (me === '1') localStorage.setItem('ggp-me', '1'); else if (me === '0') localStorage.removeItem('ggp-me');
    if (me !== null && history.replaceState) {
      var a = new URL(location.href); a.searchParams.delete('ggp-me');
      history.replaceState(history.state, '', a.pathname + a.search + a.hash);
    }
    if (localStorage.getItem('ggp-me') === '1') why = 'me';
  } catch (e) {}
  if (location.protocol !== 'https:' || !/\.netlify\.app$/.test(h)) why = 'local';
  else if (h.indexOf('--') >= 0) why = 'preview';
  else if (navigator.webdriver) why = 'automated';
  var mine = false;
  try { mine = localStorage.getItem('ggp-me') === '1'; } catch (e) {}
  window.ggpCount = { ok: !why, why: why, me: mine };
  if (!why || !window.fetch) return;
  var f = window.fetch;
  window.fetch = function (input, init) {
    try {
      var u = typeof input === 'string' ? input : (input && input.url) || '';
      if (u.indexOf('https://tally.yuki.sh/counters/') === 0 && init && String(init.method || '').toUpperCase() === 'POST')
        return f.call(this, u, { cache: 'no-store' });   // read only: nothing counted
    } catch (e) {}
    return f.apply(this, arguments);
  };
})();
'''

LANG_CORE = r'''
(function () {
  if (window.ggpLang) return;
  var KEY = 'ggp-lang', I18N = __I18N__, SITES = __SITES__;
  var q = null, saved = null, lang, explicit = false;
  try { q = new URLSearchParams(location.search).get('lang'); } catch (e) {}
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  if (q === 'en' || q === 'es') { lang = q; explicit = true; if (saved !== q) { try { localStorage.setItem(KEY, q); } catch (e) {} } }
  else if (saved === 'en' || saved === 'es') { lang = saved; explicit = true; }
  else {
    var ua = navigator.userAgent || '';
    var mobile = /iPhone|iPad|iPod|Android/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    var first = (navigator.languages && navigator.languages[0]) || navigator.language || '';
    lang = mobile && /^es\b/i.test(first) ? 'es' : 'en';
  }
  var es = lang === 'es';
  if (I18N) document.documentElement.lang = es ? 'es-MX' : 'en';
  var MON = { en: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],
              es: ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'] };
  var ATTRS = ['title', 'placeholder', 'aria-label', 'alt', 'value', 'content'];
  var ours = function (host) { return SITES.indexOf(host.replace(/\.netlify\.app$/, '').replace(/^[a-z0-9-]+--/, '')) >= 0 && /\.netlify\.app$/.test(host); };
  var markOnly = false;
  var withLang = function (href) {
    try {
      var u = new URL(href, location.href);
      if (!/^https?:$/.test(u.protocol) || !ours(u.hostname)) return href;
      if (explicit || !markOnly) u.searchParams.set('lang', lang);
      if (window.ggpCount && window.ggpCount.me) u.searchParams.set('ggp-me', '1');   // footer v1.21: the author's mark travels
      return u.toString();
    } catch (e) { return href; }
  };
  var G = window.ggpLang = {
    lang: lang, es: es, explicit: explicit, i18n: I18N,
    // L('English', 'Español'): the string for the current language (Spanish missing → English)
    L: function (en, sp) { return es && sp != null ? sp : en; },
    // dd-mmm-yyyy: 25-Nov-2026 / 25-nov-2026. Takes a Date or 'YYYY-MM-DD…'.
    date: function (d) {
      var y, m, dd;
      if (d instanceof Date) { y = d.getFullYear(); m = d.getMonth(); dd = d.getDate(); }
      else { var x = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d || '')); if (!x) return String(d || ''); y = +x[1]; m = +x[2] - 1; dd = +x[3]; }
      return (dd < 10 ? '0' : '') + dd + '-' + MON[lang][m] + '-' + y;
    },
    // any 25-Nov-2026 in a string, in the current language (25-nov-2026)
    dmy: function (str) {
      if (!es) return String(str == null ? '' : str);
      return String(str == null ? '' : str).replace(/\b(\d{1,2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-(\d{4})\b/g,
        function (m, d, mo, y) { return d + '-' + MON.es[MON.en.indexOf(mo)] + '-' + y; });
    },
    withLang: withLang,
    // Elements marked data-es="…" (innerHTML) or data-es-title, data-es-placeholder, … get their Spanish once.
    apply: function (root) {
      if (!es) return;
      root = root || document;
      var els = root.querySelectorAll('[data-es],' + ATTRS.map(function (a) { return '[data-es-' + a + ']'; }).join(','));
      for (var i = 0; i < els.length; i++) {
        var el = els[i];
        if (el.__ggpEs) continue;
        el.__ggpEs = true;
        if (el.hasAttribute('data-es') && (I18N || el.closest('.ggp-footer'))) el.innerHTML = el.getAttribute('data-es');
        for (var j = 0; j < ATTRS.length; j++) {
          var v = el.getAttribute('data-es-' + ATTRS[j]);
          if (v != null && (I18N || el.closest('.ggp-footer'))) el.setAttribute(ATTRS[j], v);
        }
      }
    },
    // Save the choice and reload in it (the page is drawn once per language).
    set: function (l) {
      if (l !== 'en' && l !== 'es') return;
      try { localStorage.setItem(KEY, l); } catch (e) {}
      if (l === 'es' && !es) { try { fetch('https://tally.yuki.sh/counters/wamware/ggp-es-picked', { method: 'POST', keepalive: true }); } catch (e) {} }
      if (l === lang && explicit) return;
      var u = new URL(location.href); u.searchParams.delete('lang');
      location.replace(u.toString());
    }
  };
  // English | Español switch: any .ggp-lang-switch holding buttons with data-ggp-lang="en" / "es".
  var mark = function () {
    var bs = document.querySelectorAll('.ggp-lang-switch [data-ggp-lang]');
    for (var i = 0; i < bs.length; i++) {
      var on = bs[i].getAttribute('data-ggp-lang') === lang;
      bs[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      bs[i].classList.toggle('on', on);
    }
  };
  document.addEventListener('click', function (ev) {
    var t = ev.target instanceof Element ? ev.target : null;
    var b = t && t.closest('.ggp-lang-switch [data-ggp-lang]');
    if (b) { ev.preventDefault(); G.set(b.getAttribute('data-ggp-lang')); return; }
    // carry the choice to the suite's other sites (each keeps its own storage)
    var carry = explicit || (window.ggpCount && window.ggpCount.me);
    var a = carry && t && t.closest('a[href]');
    if (a) { markOnly = true; var h = withLang(a.href); markOnly = false; if (h !== a.href) a.href = h; }
  }, true);
  var links = function () {
    if (!explicit && !(window.ggpCount && window.ggpCount.me)) return;
    markOnly = true;
    var as = document.querySelectorAll('a[href]');
    for (var i = 0; i < as.length; i++) { var h = withLang(as[i].href); if (h !== as[i].href) as[i].href = h; }
    markOnly = false;
  };
  document.addEventListener('DOMContentLoaded', function () { G.apply(); mark(); links(); });
  G.mark = mark;
})();
'''


LANG_CSS = '''
/* v1.15: English | Español switch (App Conventions "Language"); sits at the right end of the title row */
.ggp-lang-switch{ display:inline-flex; flex-shrink:0; border:1px solid #f5a623; border-radius:16px; overflow:hidden;
  font:600 12.5px/1 'IBM Plex Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; }
.ggp-lang-switch button{ margin:0; padding:7px 12px; border:0; background:transparent; color:#f5a623; font:inherit; cursor:pointer; }
.ggp-lang-switch button + button{ border-left:1px solid #f5a623; }
.ggp-lang-switch button.on, .ggp-lang-switch button[aria-pressed="true"]{ background:#f5a623; color:#10141a; }
.ggp-lang-switch button:not(.on):hover{ background:rgba(245,166,35,.15); }
.ggp-lang-switch button:focus-visible{ outline:2px solid #e7e4dc; outline-offset:-3px; }
@media (max-width:400px){ .ggp-lang-switch button{ padding:7px 9px; font-size:12px; } }
@media print{ .ggp-lang-switch{ display:none !important; } }'''


def head_block(cfg):
    core = LANG_CORE.replace('__I18N__', 'true' if cfg.get('es') else 'false').replace(
        '__SITES__', '[' + ','.join(f"'{x}'" for x in SITES) + ']')
    css = LANG_CSS + (ZOOM90_CSS if cfg.get('zoom90') else '')
    return CSS.replace('/*__LANG_CSS__*/', css).replace('<!--__LANG_JS__-->', '<script>' + COUNT_GUARD + core + '</script>')


# zoom90 (see APPS): computers only; phones and tablets keep their size.
ZOOM90_CSS = '''
/* zoom90 (App Conventions §3b, 21-Dec-2026): on computers the page at 90%, as Cmd-minus */
@media (min-width:900px) and (hover:hover) and (pointer:fine){ html{ zoom:.9; } }'''


CSS = f'''<!-- GGP-FOOTER-CSS START {VERSION} · shared footer styles + language core, App Conventions §5b · master: Control Panel repo tools/ggp-footer -->
<!--__LANG_JS__-->
<style>
.ggp-footer{{
  --ggp-amber:#f5a623; --ggp-muted:#8b93a1; --ggp-bezel:#2a323f; --ggp-bezel-hi:#3a4454;
  box-sizing:border-box; width:100%; max-width:640px; margin:28px auto 0; padding:16px 0 8px;
  border-top:1px solid var(--ggp-bezel); text-align:center;
  font-family:'IBM Plex Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
  font-size:11px; line-height:1.5; color:var(--ggp-muted);
}}
.ggp-footer *, .ggp-footer *::before, .ggp-footer *::after{{ box-sizing:border-box; }}
.ggp-footer .ggp-back{{ margin:0 0 12px; }}
.ggp-footer .ggp-back a{{
  display:inline-block; padding:6px 14px; border:1px solid var(--ggp-bezel-hi); border-radius:5px;
  background:var(--ggp-bezel); color:var(--ggp-amber); font-size:12px; font-weight:500; text-decoration:none;
}}
.ggp-footer .ggp-back a:hover{{ background:var(--ggp-bezel-hi); color:var(--ggp-amber); text-decoration:none; }}
.ggp-footer .ggp-extra{{ margin:0 0 6px; text-wrap:balance; }}
.ggp-footer .ggp-credit{{ margin:0; }}
.ggp-footer .ggp-extra a, .ggp-footer .ggp-credit a{{
  color:var(--ggp-muted); text-decoration:none; border-bottom:1px solid var(--ggp-bezel-hi); padding-bottom:1px;
}}
.ggp-footer .ggp-extra a:hover, .ggp-footer .ggp-credit a:hover{{ color:var(--ggp-amber); border-bottom-color:var(--ggp-amber); }}
.ggp-footer .ggp-count{{ margin-top:6px; }}
.ggp-footer .ggp-count:empty{{ display:none; }}
.ggp-footer .ggp-count a{{ color:inherit; text-decoration:none; border-bottom:1px dotted var(--ggp-bezel-hi); padding-bottom:1px; }}
.ggp-footer .ggp-count a:hover{{ color:var(--ggp-amber); border-bottom-color:var(--ggp-amber); }}
.ggp-footer .ggp-actions{{ display:flex; flex-wrap:wrap; justify-content:center; gap:8px; margin-top:12px; }}
.ggp-footer .ggp-pill{{
  display:inline-flex; align-items:center; gap:7px; margin:0; padding:8px 16px;
  border:1px solid var(--ggp-bezel-hi); border-radius:20px; background:transparent; color:var(--ggp-muted);
  font:inherit; font-size:12.5px; line-height:1.2; cursor:pointer; transition:color .15s ease, border-color .15s ease;
}}
.ggp-footer a.ggp-pill{{ text-decoration:none; }}
/* v1.6: shown under a feedback button when no email app opened */
.ggp-fb-note{{ flex-basis:100%; margin:10px auto 0; max-width:460px; padding:10px 12px; border:1px solid #3a4454; border-radius:6px;
  font:12px/1.5 'IBM Plex Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; color:#8b93a1; text-align:center; }}
.ggp-fb-note b{{ color:#e7e4dc; font-weight:500; user-select:all; }}
.ggp-fb-note button{{ margin-left:8px; padding:3px 10px; border:1px solid #3a4454; border-radius:12px; background:transparent;
  color:#f5a623; font:inherit; cursor:pointer; }}
.ggp-footer .ggp-pill:hover{{ color:var(--ggp-amber); border-color:var(--ggp-amber); background:transparent; }}
.ggp-footer .ggp-pill svg{{ width:15px; height:15px; flex-shrink:0; }}
.ggp-footer .ggp-pill span{{ text-wrap:balance; }}
@media (max-width:400px){{ .ggp-footer .ggp-pill{{ font-size:12px; padding:8px 12px; gap:6px; }} }}
.ggp-footer a:focus-visible, .ggp-footer .ggp-pill:focus-visible{{ outline:2px solid var(--ggp-amber); outline-offset:2px; }}
/* v1.18: floating Feedback button, bottom right (Wayne, 04-Dec-2026, after the Mexican Airstrips trial). Built by the
   footer script. Phones: round icon only; wider: icon + "Feedback". Uses the page's tokens where it has them. */
.ggp-fab-wrap{{ position:fixed; z-index:2500; right:max(14px, env(safe-area-inset-right)); bottom:max(14px, calc(env(safe-area-inset-bottom) + 6px));
  transition:opacity .2s ease, transform .2s ease; }}
.ggp-fab-wrap.off{{ opacity:0; pointer-events:none; }}
.ggp-fab{{ display:inline-flex; align-items:center; gap:7px; margin:0; padding:9px 16px 9px 14px; border:1px solid var(--amber-dim, #7a5a1e);
  border-radius:22px; background:var(--bg-panel, #1b222c); color:var(--text-primary, #e7e4dc); cursor:pointer;
  font:500 13px/1.2 'IBM Plex Sans', system-ui, -apple-system, sans-serif; box-shadow:0 6px 20px rgba(0,0,0,.45);
  transition:border-color .15s ease, color .15s ease; -webkit-tap-highlight-color:transparent; }}
.ggp-fab svg{{ width:17px; height:17px; flex-shrink:0; color:var(--amber, #f5a623); }}
.ggp-fab:hover{{ border-color:var(--amber, #f5a623); color:var(--amber, #f5a623); }}
.ggp-fab:focus-visible, .ggp-fab-x:focus-visible{{ outline:2px solid var(--amber, #f5a623); outline-offset:2px; }}
.ggp-fab-x{{ position:absolute; top:-9px; left:-9px; width:22px; height:22px; padding:0; border-radius:50%;
  border:1px solid var(--bezel-hi, #3a4454); background:var(--bg-deep, #10141a); color:var(--text-muted, #8b93a1);
  font:13px/20px 'IBM Plex Sans', sans-serif; text-align:center; cursor:pointer; opacity:.85; }}
.ggp-fab-x:hover{{ color:var(--text-primary, #e7e4dc); opacity:1; }}
.ggp-fab-note{{ position:absolute; right:0; bottom:calc(100% + 10px); width:min(300px, calc(100vw - 28px)); padding:10px 12px;
  border:1px solid var(--bezel-hi, #3a4454); border-radius:8px; background:var(--bg-panel, #1b222c); box-shadow:0 6px 20px rgba(0,0,0,.45);
  font:12px/1.5 'IBM Plex Sans', system-ui, sans-serif; color:var(--text-muted, #8b93a1); }}
.ggp-fab-note b{{ color:var(--text-primary, #e7e4dc); font-weight:500; user-select:all; }}
.ggp-fab-note button{{ margin-left:8px; padding:3px 10px; border:1px solid var(--bezel-hi, #3a4454); border-radius:12px; background:transparent;
  color:var(--amber, #f5a623); font:inherit; cursor:pointer; }}
@media (max-width:600px){{
  .ggp-fab{{ width:46px; height:46px; padding:0; justify-content:center; border-radius:50%; }}
  .ggp-fab svg{{ width:20px; height:20px; }}
  .ggp-fab .ggp-fab-label{{ position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; }}
}}
@media print{{ .ggp-fab-wrap{{ display:none !important; }} }}
/* v1.17: the row at the top left that holds the ‹ All Apps › nav (ggp-nav.js); here so its height is set before the script runs */
.ggp-nav-row{{ display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; margin:0 0 8px; min-height:28px; }}
@media print{{ .ggp-nav-row{{ display:none !important; }} }}
@media print{{
  .ggp-footer .ggp-back, .ggp-footer .ggp-extra, .ggp-footer .ggp-count, .ggp-footer .ggp-actions{{ display:none !important; }}
  .ggp-footer{{ border-top:0; margin-top:8px; padding-top:0; }}
}}/*__LANG_CSS__*/
</style>
<!-- GGP-FOOTER-CSS END -->'''

JS = f'''<!-- GGP-FOOTER-JS START {VERSION} · shared footer script, App Conventions §6a/§6b · master: Control Panel repo tools/ggp-footer -->
<script>
(() => {{
  if (window.__ggpFooter) return;
  window.__ggpFooter = true;
  // v1.21 (Wayne, 13-Dec-2026): one sender for the Control Panel's /api/hit (App Conventions §6b). ev '' = this page was
  // opened (sent with the Tally hits below); 'share-sheet' / 'share-copy' / 'share-email' / 'share-cancel' = how a tap on a
  // Share pill (any .ggp-share button) ended. Sends the app's site name, a random id this browser keeps for this app (only
  // a hash of it is stored), whether that id was just made, phone/tablet/desktop, Home Screen or browser, the referring
  // site's host name and the language. Country, state and city come from Netlify's geolocation of the request; no address
  // is stored. Sends nothing wherever window.ggpCount says not to count (previews, local copies, automation, ?ggp-me=1).
  // On a Control Panel preview, ?ggp-count-test=1 sends to that preview's own /api/hit, which writes to a test store.
  const ggpSend = (evName) => {{
    const gc = window.ggpCount || {{ ok: true }};
    const test = !gc.ok && gc.why === 'preview' && /[?&]ggp-count-test=1/.test(location.search);
    if (!gc.ok && !test) return;
    try {{
      let vid = '', fresh = 0;
      try {{
        vid = localStorage.getItem('ggp-vid') || '';
        if (!/^[0-9a-f]{{16}}$/.test(vid)) {{
          vid = Array.from(crypto.getRandomValues(new Uint8Array(8)), b => b.toString(16).padStart(2, '0')).join('');
          localStorage.setItem('ggp-vid', vid);
          fresh = !evName && localStorage.getItem('ggp-vid') === vid ? 1 : 0;
        }}
      }} catch (e) {{ vid = ''; }}
      const ua = navigator.userAgent || '';
      const dev = (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) || (/Android/.test(ua) && !/Mobile/.test(ua))) ? 'tablet'
        : /iPhone|iPod|Android|Mobile/.test(ua) ? 'phone' : 'desktop';
      const hs = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone ? 1 : 0;
      let ref = '';
      try {{ ref = document.referrer ? new URL(document.referrer).hostname : ''; }} catch (e) {{}}
      const body = JSON.stringify({{ app: location.hostname.split('.')[0].replace(/^[a-z0-9-]+--/, ''), ev: evName, vid, fresh, dev, hs, ref,
        es: window.ggpLang && window.ggpLang.es ? 1 : 0 }});
      const url = (test ? location.origin + '/' : '{CONTROL_PANEL_URL}') + 'api/hit';
      // text/plain body, so no CORS preflight; sendBeacon also survives the page closing or the mail app taking over
      if (!(navigator.sendBeacon && navigator.sendBeacon(url, body)))
        fetch(url, {{ method: 'POST', body, keepalive: true, mode: 'no-cors' }}).catch(() => {{}});
    }} catch (e) {{ /* never block the app */ }}
  }};
  // Every app's footer share button shares the Control Panel, not the app itself.
  // v1.15: shared from a Spanish page, the link carries ?lang=es (Spanish preview card, Control Panel opens in Spanish)
  const SHARE_URL   = '{CONTROL_PANEL_URL}' + (window.ggpLang && window.ggpLang.es ? '?lang=es' : '');
  const SHARE_TITLE = window.ggpLang && window.ggpLang.es ? 'Apps de GeezerGeek Pilot' : '{SHARE_TITLE}';
  const L = (en, es) => (window.ggpLang ? window.ggpLang.L(en, es) : en);
  const SHARE_TEXT  = L('{SHARE_TEXT}', '{ES["share_text"]}');
  if (window.ggpLang) window.ggpLang.apply(document.querySelector('.ggp-footer') || document);
  const flash = (btn) => {{
    if (btn.dataset.ggpBusy) return;
    btn.dataset.ggpBusy = '1';
    const label = btn.querySelector('span') || btn;
    const original = label.textContent;
    label.textContent = label === btn ? L('Link copied!', '¡Enlace copiado!') : L('Link copied to clipboard!', '¡Enlace copiado al portapapeles!');
    setTimeout(() => {{ label.textContent = original; delete btn.dataset.ggpBusy; }}, 2200);
  }};
  // One listener on the document, so it also covers footers an app draws later and any other
  // button given the ggp-share class.
  document.addEventListener('click', async (ev) => {{
    const btn = ev.target instanceof Element ? ev.target.closest('.ggp-share') : null;
    if (!btn) return;
    ev.preventDefault();
    if (navigator.share) {{
      // v1.19: share sheet gets only title + link, so the message is just the preview card (Wayne, 10-Dec-2026); SHARE_TEXT stays for the email fallback
      try {{ await navigator.share({{ title: SHARE_TITLE, url: SHARE_URL }}); ggpSend('share-sheet'); return; }}
      catch (err) {{ if (err && err.name === 'AbortError') {{ ggpSend('share-cancel'); return; }} /* else fall through */ }}
    }}
    try {{
      await navigator.clipboard.writeText(SHARE_URL);
      flash(btn);
      ggpSend('share-copy');
    }} catch (err) {{
      ggpSend('share-email');
      window.location.href = 'mailto:?subject=' + encodeURIComponent(SHARE_TITLE)
        + '&body=' + encodeURIComponent(SHARE_TEXT + ' ' + SHARE_URL);
    }}
  }});
  // v1.6 feedback: any element with class ggp-feedback opens an email to Wayne naming its data-app.
  // If no email app takes over within ~1.5 s (page still focused), show the address with a Copy button.
  // v1.18: one function for the footer pill (subject only, empty body, v1.8) and the floating button (adds a context line).
  const ADDR = ['{FEEDBACK_USER}', '{FEEDBACK_DOMAIN}'].join('@');
  const sendFeedback = (app, body, showNote) => {{
    let left = false;
    const onLeave = () => {{ left = true; }};
    window.addEventListener('blur', onLeave, {{ once: true }});
    document.addEventListener('visibilitychange', onLeave, {{ once: true }});
    window.location.href = 'mailto:' + ADDR + '?subject=' + encodeURIComponent('GeezerGeek feedback: ' + app)
      + (body ? '&body=' + encodeURIComponent(body) : '');
    setTimeout(() => {{
      window.removeEventListener('blur', onLeave);
      document.removeEventListener('visibilitychange', onLeave);
      if (left || !document.hasFocus()) return;           // an email app opened
      const note = document.createElement('div');
      note.setAttribute('role', 'status');
      note.innerHTML = L('No email app opened? Write to ', '¿No se abrió tu app de correo? Escribe a ') + '<b></b><button type="button">' + L('Copy address', 'Copiar dirección') + '</button>';
      note.querySelector('b').textContent = ADDR;
      note.querySelector('button').addEventListener('click', async (e) => {{
        try {{ await navigator.clipboard.writeText(ADDR); e.target.textContent = L('Copied', 'Copiada'); }}
        catch (err) {{ e.target.textContent = L('Select it above', 'Selecciónala arriba'); }}
      }});
      showNote(note);
    }}, 1500);
  }};
  document.addEventListener('click', (ev) => {{
    const btn = ev.target instanceof Element ? ev.target.closest('.ggp-feedback') : null;
    if (!btn) return;
    ev.preventDefault();
    // v1.8: subject only, empty body (no page link or device string), per Wayne
    sendFeedback(btn.dataset.app || document.title, '', (note) => {{
      const host = btn.parentElement;
      if (host.querySelector('.ggp-fb-note')) return;
      note.className = 'ggp-fb-note';
      host.appendChild(note);
    }});
  }});
  // v1.18 floating Feedback button (Wayne, 04-Dec-2026; trial in Mexican Airstrips v1.19). Bottom right, above the page
  // but under the apps' own pop-ups. × hides it for this browser session. Fades out while a Feedback pill or button is on
  // screen (the footer's; the Control Panel's under its purpose line), while the map is expanded, or while a full-screen
  // cover or dialog is up. Lifts above map controls and anything marked data-ggp-fab-avoid that it would cover.
  // Its email ends with one context line (app and version, device, OS, browser, window size), which Wayne asked for.
  (() => {{
    const ft = document.querySelector('.ggp-footer');
    if (ft && ft.dataset.ggpFab === 'off') return;
    try {{ if (sessionStorage.getItem('ggpFabHidden') === '1') return; }} catch (e) {{ /* storage blocked: show it */ }}
    const wrap = document.createElement('div');
    wrap.className = 'ggp-fab-wrap off';
    wrap.innerHTML = '<button class="ggp-fab" type="button">{FEEDBACK_ICON}<span class="ggp-fab-label"></span></button>'
      + '<button class="ggp-fab-x" type="button">×</button>';
    const fab = wrap.firstChild, x = wrap.lastChild;
    fab.querySelector('.ggp-fab-label').textContent = L('Feedback', 'Comentarios');
    fab.title = L('Feedback to GeezerGeek Pilot (opens your email app)', 'Comentarios a GeezerGeek Pilot (abre tu app de correo)');
    fab.setAttribute('aria-label', fab.title);
    x.title = L('Hide this button until you next open the app', 'Ocultar este botón hasta que vuelvas a abrir la app');
    x.setAttribute('aria-label', x.title);
    document.body.appendChild(wrap);
    const seen = new Set();
    let raf = 0, curLift = 0;
    const soon = () => {{ if (!raf) raf = requestAnimationFrame(() => {{ raf = 0; update(); }}); }};
    const io = 'IntersectionObserver' in window ? new IntersectionObserver((es) => {{
      es.forEach((e) => {{ if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }}); soon();
    }}) : null;
    const watch = () => {{ if (io) document.querySelectorAll('.ggp-feedback').forEach((b) => {{ if (!b.dataset.ggpFabSeen) {{ b.dataset.ggpFabSeen = '1'; io.observe(b); }} }}); }};
    const covered = () => {{   // a full-screen cover, an open dialog or an expanded map is up
      if (document.body.classList.contains('map-big') || document.querySelector('dialog[open]')) return true;
      let el = document.elementFromPoint(innerWidth / 2, innerHeight / 2);
      for (; el && el !== document.body; el = el.parentElement) {{
        if (getComputedStyle(el).position === 'fixed') {{ const b = el.getBoundingClientRect(); return b.width > innerWidth * 0.6 && b.height > innerHeight * 0.6; }}
      }}
      return false;
    }};
    function update() {{
      watch();
      const off = [...seen].some((b) => b.isConnected && b.offsetParent) || covered();
      wrap.classList.toggle('off', off);
      if (off) {{ const n = wrap.querySelector('.ggp-fab-note'); if (n) n.remove(); }}
      // v1.20 (Wayne, iPhone: the button bobbed up and down every second over Fly the Route's 3-D bar): the lift is worked out from
      // where the button sits without it (its rectangle less the current translate) and set only when it changes; v1.19 cleared
      // it and set it again on every check, and the .2 s transform transition made Safari animate down and back up each time
      if (off) {{ if (curLift) {{ curLift = 0; wrap.style.transform = ''; }} return; }}
      let ty = 0; try {{ ty = new DOMMatrixReadOnly(getComputedStyle(wrap).transform).m42 || 0; }} catch (e) {{ /* no transform */ }}
      const q = fab.getBoundingClientRect(), r = {{ left: q.left, right: q.right, top: q.top - ty, bottom: q.bottom - ty }};
      let lift = 0;
      document.querySelectorAll('.leaflet-control, .maplibregl-ctrl, [data-ggp-fab-avoid]').forEach((c) => {{
        const b = c.getBoundingClientRect();
        if (b.width && b.height && b.right > r.left && b.left < r.right && b.bottom > r.top && b.top < r.bottom) lift = Math.max(lift, r.bottom - b.top + 8);
      }});
      lift = Math.round(lift);
      if (lift !== curLift) {{ curLift = lift; wrap.style.transform = lift ? 'translateY(-' + lift + 'px)' : ''; }}
    }}
    addEventListener('scroll', soon, {{ passive: true }});
    addEventListener('resize', soon);
    setInterval(soon, 700);   // catches pop-ups opening and pills an app draws later
    setTimeout(soon, 300);
    x.addEventListener('click', () => {{
      try {{ sessionStorage.setItem('ggpFabHidden', '1'); }} catch (e) {{ /* hidden until reload */ }}
      wrap.remove();
    }});
    const context = () => {{
      const ua = navigator.userAgent;
      const ipad = /iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
      let dev = 'Computer', os = '', m;
      if (/iPhone/.test(ua)) dev = 'iPhone';
      else if (ipad) dev = 'iPad';
      else if (/Android/.test(ua)) dev = /Mobile/.test(ua) ? 'Android phone' : 'Android tablet';
      else if (/Macintosh/.test(ua)) dev = 'Mac';
      else if (/Windows/.test(ua)) dev = 'Windows';
      if ((dev === 'iPhone' || dev === 'iPad') && (m = /OS (\\d+)[_.](\\d+)/.exec(ua))) os = 'iOS ' + m[1] + '.' + m[2];
      else if ((m = /Android (\\d+(\\.\\d+)?)/.exec(ua))) os = 'Android ' + m[1];
      const br = /Edg/.test(ua) ? 'Edge' : /CriOS|Chrome\\//.test(ua) ? 'Chrome' : /FxiOS|Firefox\\//.test(ua) ? 'Firefox' : /Safari\\//.test(ua) ? 'Safari' : '';
      const home = navigator.standalone || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
      const verEl = document.querySelector('.ver');
      const ver = verEl ? verEl.textContent.trim() : '';
      const f = document.querySelector('.ggp-footer');
      const app = (f && f.dataset.ggpApp) || document.title;
      return [app + (/^v\\d/.test(ver) ? ' ' + ver : ''), [dev, os].filter(Boolean).join(' '), home ? 'Home Screen app' : br,
              innerWidth + '×' + innerHeight].filter(Boolean).join(' · ');
    }};
    fab.addEventListener('click', () => {{
      const f = document.querySelector('.ggp-footer');
      // The first line holds a zero-width space so mail apps keep the blank lines above the context line
      // (iPhone Gmail drops leading blank lines, which put the cursor on the context line, trial 04-Dec-2026).
      sendFeedback((f && f.dataset.ggpApp) || document.title, '\\u200B\\n\\n\\n— ' + context(), (note) => {{
        if (wrap.querySelector('.ggp-fab-note')) return;
        note.className = 'ggp-fab-note';
        wrap.appendChild(note);
        setTimeout(() => note.remove(), 12000);
      }});
    }});
  }})();
  // v1.12: every app also hits one shared Tally counter, so its `visitor` = unique visitors across all apps
  // (the Open Counts page shows it as "unique since 10-Nov-2026"). Pages that are not apps carry
  // data-ggp-all="off" on their footer. The Quiz draws its footer later, so a missing footer still counts.
  if (!document.querySelector('.ggp-footer[data-ggp-all="off"]')) {{
    fetch('https://tally.yuki.sh/counters/wamware/ggp-all', {{ method: 'POST' }}).catch(() => {{ /* never block the app */ }});
    // v1.15: and, when the page opens in Spanish, wamware/ggp-es (opens in Spanish; its visitor = Spanish users)
    if (window.ggpLang && window.ggpLang.es)
      fetch('https://tally.yuki.sh/counters/wamware/ggp-es', {{ method: 'POST' }}).catch(() => {{}});
    ggpSend('');   // v1.21: where-from ping for this open (see ggpSend above)
  }}
  // Open counter: shown only where the footer has #ggpCount (the Control Panel). Apps count silently.
  const countEl = document.getElementById('ggpCount');
  if (countEl) {{
    // v1.13: Tally (now "Tallyflare") moved to /counters/<ns>/<key>: POST records a visit and returns the
    // counts, GET only reads. The old hits URLs return 404 since ~11-Nov-2026; counts carried over.
    fetch('https://tally.yuki.sh/counters/wamware/geezer-geek-pilot-control-panel', {{ method: 'POST' }})
      .then(r => r.json())
      .then(d => {{
        const base = parseInt(countEl.dataset.base, 10) || 0;  // pre-Tally opens, App Conventions §6b
        const n = d && typeof d.visit === 'number' ? d.visit + base : null;
        if (typeof n !== 'number') return;
        const text = L('Opened ', 'Abierta ') + n.toLocaleString('en-US') + (n === 1 ? L(' time', ' vez') : L(' times', ' veces'));
        const href = countEl.dataset.href;   // v1.4: the count links to the open-counts page
        if (href) {{
          const a = document.createElement('a');
          a.href = href; a.textContent = text; a.title = L('Open counts for every app', 'Aperturas de cada app');
          countEl.replaceChildren(a);
        }} else countEl.textContent = text;
      }})
      .catch(() => {{ /* counter is a nice-to-have, never block the app */ }});
  }}
}})();
</script>
<!-- GGP-FOOTER-JS END -->'''


def footer_html(cfg):
    lines = [f'<!-- GGP-FOOTER START {VERSION} · shared footer, App Conventions §5a · master: Control Panel repo tools/ggp-footer -->',
             '<footer class="ggp-footer"' + ('' if cfg.get('all_count', True) else ' data-ggp-all="off"')
             + ('' if cfg.get('fab', True) else ' data-ggp-fab="off"')
             + ' data-ggp-app="' + cfg.get('label', cfg['key']).replace('"', '&quot;') + '">']
    if cfg.get('back', True):
        lines.append(f'  <div class="ggp-back"><a href="{CONTROL_PANEL_URL}" data-es="{ES["back"]}">&larr; Back to GeezerGeek Pilot Apps</a></div>')
    for text, url in cfg.get('extras', []):
        lines.append(f'  <div class="ggp-extra"><a href="{url}" target="_blank" rel="noopener">{text}</a></div>')
    # v1.3: only "airports visited" is the link (Wayne, 29-Oct-2026)
    name = (f'Wayne McClelland (<a href="{AIRPORTS_URL}" target="_blank" rel="noopener" data-es="{ES["airports"]}">airports visited</a>)'
            if cfg.get('credit_link', True) else 'Wayne McClelland')
    lines.append(f'  <div class="ggp-credit">{name}, <a href="{YOUTUBE_URL}" target="_blank" rel="noopener">GeezerGeek Pilot</a>, '
                 f'<a href="{REFERENCE_URL}" target="_blank" rel="noopener" data-es="{ES["reference"]}">Reference Materials</a>, '
                 f'<a href="{DATA_URL}" target="_blank" rel="noopener" data-es="{ES["data"]}">Data sources</a></div>')
    if cfg.get('count'):
        base = cfg.get('count_base', 0)
        attr = f' data-base="{base}"' if base else ''
        if cfg.get('count_href'):
            attr += f' data-href="{cfg["count_href"]}"'
        lines.append(f'  <div class="ggp-count" id="ggpCount"{attr}></div>')
    lines.append('  <div class="ggp-actions">')
    lines.append(f'    <button class="ggp-pill ggp-share" type="button">{SHARE_ICON}<span data-es="{ES["share"]}">{SHARE_LABEL}</span></button>')
    if cfg.get('feedback', True):
        app = cfg.get('label', cfg['key']).replace('"', '&quot;')
        lines.append(f'    <button class="ggp-pill ggp-feedback" type="button" data-app="{app}">{FEEDBACK_ICON}<span data-es="{ES["feedback"]}">{FEEDBACK_LABEL}</span></button>')
    if cfg.get('videos', True):
        lines.append(f'    <a class="ggp-pill ggp-videos" href="{VIDEOS_URL}" target="_blank" rel="noopener">{VIDEOS_ICON}<span data-es="{ES["videos"]}">{VIDEOS_LABEL}</span></a>')
    if cfg.get('install'):
        bid, label = cfg['install']
        lines.append(f'    <button class="ggp-pill" id="{bid}" type="button" style="display:none;">{INSTALL_ICON}<span data-es="{INSTALL_ES.get(label, label)}">{label}</span></button>')
    lines.append('  </div>')
    lines.append('</footer>')
    lines.append('<!-- GGP-FOOTER END -->')
    return '\n'.join(lines)


BLOCKS = [
    ('css', re.compile(r'<!-- GGP-FOOTER-CSS START.*?<!-- GGP-FOOTER-CSS END -->', re.S)),
    ('html', re.compile(r'<!-- GGP-FOOTER START.*?<!-- GGP-FOOTER END -->', re.S)),
    ('js', re.compile(r'<!-- GGP-FOOTER-JS START.*?<!-- GGP-FOOTER-JS END -->', re.S)),
]


def js_block(cfg):
    if not cfg.get('nav', True):
        return JS
    return JS.replace('</script>\n<!-- GGP-FOOTER-JS END -->', '</script>\n' + NAV_TAG + '\n<!-- GGP-FOOTER-JS END -->')


def render(cfg):
    return {'css': head_block(cfg), 'html': footer_html(cfg), 'js': js_block(cfg)}


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    root = Path(argv[1])
    check = '--check' in argv
    status = 0
    for app, cfg in APPS.items():
        path = root / cfg.get('repo', app) / cfg['file']
        if not path.exists():
            print(f'{app}: MISSING {path}')
            status = 1
            continue
        src = path.read_text(encoding='utf-8')
        want = render(dict(cfg, key=app))
        out = src
        problems = []
        for key, rx in BLOCKS:
            found = rx.findall(out)
            if len(found) != 1:
                problems.append(f'{key} block found {len(found)}x')
                continue
            out = rx.sub(lambda m: want[key], out, count=1)
        if cfg.get('nav', True) and 'id="ggpNav"' not in out:
            problems.append('no <nav id="ggpNav"> placeholder in the header (App Conventions §4a)')
        if problems:
            print(f'{app}: {"; ".join(problems)}')
            status = 1
            continue
        if out == src:
            print(f'{app}: up to date')
        elif check:
            print(f'{app}: DRIFT (run without --check to rewrite)')
            status = 1
        else:
            path.write_text(out, encoding='utf-8')
            print(f'{app}: updated')
    return status


if __name__ == '__main__':
    sys.exit(main(sys.argv))
