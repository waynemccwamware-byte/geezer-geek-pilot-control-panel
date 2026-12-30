/* GeezerGeek Pilot app-to-app navigation  ‹  All Apps  ›   (App Conventions §4a, 02-Dec-2026)
 *
 * The ONE copy, served by the Control Panel at
 *   https://geezer-geek-pilot-control-panel.netlify.app/ggp-nav.js
 * Each app has, at the top left of its header:
 *   <nav id="ggpNav" class="ggp-nav" aria-label="GeezerGeek Pilot apps"></nav>
 * and before </body>:
 *   <script src="https://geezer-geek-pilot-control-panel.netlify.app/ggp-nav.js" defer></script>
 *
 * APPS below is the order of the cards on the Control Panel (top to bottom, left to right).
 * When a card is added, moved or renamed on the Control Panel, change it here too — nowhere else.
 * Reminder: Mexican Airstrips leaves New on 20-Jan-2027 (to Weather, Avionics & Your EFB) and
 * Planning Emergency Airstrips on 22-Jan-2027 (to Time, Route & Fuel Planning): reorder then.
 *
 * Prev / next wrap around. Cmd-[ / Cmd-] (Ctrl- off a Mac) go to the previous / next app.
 * On touch screens a horizontal swipe (away from maps, inputs, sideways-
 * scrolling boxes and pop-ups) does the same, with the destination's name sliding in from the edge.
 */
(function () {
  'use strict';
  var NAV_VERSION = 'v1.10 · 30-Dec-2026';   // v1.1: Cmd-[ / Cmd-] (Ctrl- off a Mac) for previous / next app
  // v1.2 (Wayne, 21-Dec-2026): data-ggp-nav="home" on the <nav> shows only the All Apps button (no arrows, no Cmd-[ / ],
  // no swipe), for pages that aren't apps: the Open Counts page.
  var CP = 'https://geezer-geek-pilot-control-panel.netlify.app/';
  var APPS = [
    // [netlify site name, English name, Spanish name (only where the app has a Spanish UI)]
    ['fly-the-route', 'Fly the Route — thru 3D Airspace'],   // 10-Dec-2026; in New from 12-Dec-2026 (Control Panel v1.51)
    ['fly-the-approach-at-any-airport', 'Fly the Approach — at any Airport*', 'Volar la aproximación: en cualquier aeropuerto*'],   // 12-Dec-2026 (Control Panel v1.51)
    ['airfield-kml-builder', 'Mexican Airstrips for your EFB and Sim', 'Pistas mexicanas para tu EFB y simulador'],
    ['emergency-airstrips-mexico', 'Planning Emergency Airstrips in Mexico', 'Planeación de pistas de emergencia en México'],
    ['piston-ga-stats', 'GA Accident Stats'],
    ['tracking-piston-ga-accidents', 'Tracking Piston GA Accidents'],
    ['weather-history-probability', 'Weather History and Probability'],
    ['digital-autopilots-quiz', 'Know the Score(board)? – a Quiz'],
    ['claude-foreflight-primer', 'Claude + ForeFlight Primer'],
    ['calibrating-plan-to-actual', 'Calibrating your Plan to Actual Flight Data'],
    ['tec-route-lookup', 'TEC Route Lookup'],
    ['clearance-delivery', 'Clearance Delivery Trainer'],
    ['atc-chair-fly-trainer', 'ATC Chair-Fly Trainer'],
    ['days-flight-schedule', "Day's Flight Schedule"],
    ['fuel-to-add', 'How Much Fuel to Add?'],
    ['checklist-outside-usa', 'Checklist for Flying Outside the USA'],   // 30-Dec-2026 (Control Panel v1.71)
  ];

  // v1.3 (21-Dec-2026): apps served under the Control Panel's own address, so iOS keeps the Home Screen app full screen.
  var PATHS = {
    'airfield-kml-builder': '/mexican-airstrips/',
    'fly-the-approach-at-any-airport': '/fly-the-approach/',
    'fly-the-route': '/fly-the-route/',
    'emergency-airstrips-mexico': '/emergency-airstrips/',
    'piston-ga-stats': '/accident-stats/',
    'weather-history-probability': '/weather-history/',
    'digital-autopilots-quiz': '/autopilots-quiz/',
    'claude-foreflight-primer': '/claude-foreflight-primer/',
    'tec-route-lookup': '/tec-routes/',
    'fuel-to-add': '/fuel-to-add/',
    'atc-chair-fly-trainer': '/atc-chair-fly/',
    'clearance-delivery': '/clearance-delivery/',
    'tracking-piston-ga-accidents': '/accident-tracking/',
    'days-flight-schedule': '/flight-schedule/',
    'calibrating-plan-to-actual': '/calibrating/',
    'checklist-outside-usa': '/outside-usa-checklist/'
  };
  var CP_SITE = 'geezer-geek-pilot-control-panel';
  var HOME = navigator.standalone === true || !!(window.matchMedia && matchMedia('(display-mode: standalone)').matches);

  if (window.__ggpNav) return;
  window.__ggpNav = NAV_VERSION;

  var G = window.ggpLang;
  var es = !!(G && G.es);
  var L = function (en, sp) { return es && sp ? sp : en; };
  var withLang = function (u) { return G && G.withLang ? G.withLang(u) : u; };
  var MAC = /Mac|iPhone|iPad|iPod/.test(navigator.platform || navigator.userAgent);
  var KEY = MAC ? '⌘' : 'Ctrl-';

  // Which app is this? (deploy previews are "<id>--<site>.netlify.app")
  var site = location.hostname.replace(/\.netlify\.app$/, '').replace(/^[a-z0-9-]+--/, '');
  var onCP = site === CP_SITE;
  if (onCP) { CP = location.origin + '/'; for (var p in PATHS) if (location.pathname.indexOf(PATHS[p]) === 0) site = p; }
  var i = -1;
  for (var k = 0; k < APPS.length; k++) if (APPS[k][0] === site) i = k;
  var n = APPS.length;
  var app = function (j) {
    var a = APPS[(j + n) % n];
    return { url: withLang(onCP && HOME && PATHS[a[0]] ? location.origin + PATHS[a[0]] : 'https://' + a[0] + '.netlify.app/'), name: L(a[1], a[2]) };
  };
  // An app not in the list (or a local copy) still gets All Apps; prev/next start from the ends.
  var prev = app(i < 0 ? n - 1 : i - 1), next = app(i < 0 ? 0 : i + 1);

  // ---- styles (own color values, like the footer, so every app matches) ----
  var css = [
    '.ggp-nav{ display:inline-flex; align-items:stretch; flex-shrink:0; border:1px solid #f5a623; border-radius:16px;',
    '  font:600 12.5px/1 "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif; }',
    '.ggp-nav:empty{ display:none; }',
    '.ggp-nav a{ position:relative; display:inline-flex; align-items:center; gap:6px; padding:7px 12px; color:#f5a623;',
    '  text-decoration:none; white-space:nowrap; -webkit-tap-highlight-color:transparent; }',
    '.ggp-nav a + a{ border-left:1px solid #f5a623; }',
    '.ggp-nav a:first-child{ border-radius:15px 0 0 15px; } .ggp-nav a:last-child{ border-radius:0 15px 15px 0; }',
    '.ggp-nav a:hover{ background:rgba(245,166,35,.15); }',
    '.ggp-nav a:focus-visible{ outline:2px solid #e7e4dc; outline-offset:-3px; }',
    '.ggp-nav .ggp-nav-arrow{ padding:5.75px 11px; font-size:15px; }',
    '.ggp-nav .ggp-nav-arrow::after{ content:""; position:absolute; inset:-9px 0; }',   /* taller tap target, same look */
    '.ggp-nav svg{ width:13px; height:13px; flex-shrink:0; }',
    '@media (max-width:400px){ .ggp-nav a{ padding:7px 9px; font-size:12px; } .ggp-nav .ggp-nav-arrow{ padding:5.75px 10px; font-size:15px; } }',
    '@media print{ .ggp-nav, .ggp-nav-peek{ display:none !important; } }',
    /* swipe peek: the destination's name slides in from the edge the finger is leaving */
    '.ggp-nav-peek{ position:fixed; top:50%; z-index:5000; max-width:min(72vw,300px); padding:10px 14px; border:1px solid #f5a623;',
    '  background:#1b222c; color:#e7e4dc; font:500 13.5px/1.35 "IBM Plex Sans", system-ui, sans-serif;',
    '  box-shadow:0 8px 28px rgba(0,0,0,.55); pointer-events:none; opacity:0; transform:translateY(-50%);',
    '  transition:opacity .12s; }',
    '.ggp-nav-peek small{ display:block; color:#f5a623; font:600 11.5px/1.3 "IBM Plex Sans", system-ui, sans-serif; margin-bottom:3px; }',
    '.ggp-nav-peek.l{ left:0; border-left:0; border-radius:0 12px 12px 0; }',
    '.ggp-nav-peek.r{ right:0; border-right:0; border-radius:12px 0 0 12px; text-align:right; }',
    '.ggp-nav-peek.go{ background:#f5a623; color:#10141a; } .ggp-nav-peek.go small{ color:#10141a; }'
  ].join('\n');
  var st = document.createElement('style');
  st.id = 'ggp-nav-css';
  st.textContent = css;
  document.head.appendChild(st);

  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var GRID = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><rect x="3" y="3" width="7.5" height="7.5" rx="1.6"/>' +
             '<rect x="13.5" y="3" width="7.5" height="7.5" rx="1.6"/><rect x="3" y="13.5" width="7.5" height="7.5" rx="1.6"/>' +
             '<rect x="13.5" y="13.5" width="7.5" height="7.5" rx="1.6"/></svg>';

  var homeOnly = function () { var nv = document.getElementById('ggpNav'); return !!(nv && nv.getAttribute('data-ggp-nav') === 'home'); };
  function render() {
    var nav = document.getElementById('ggpNav');
    if (!nav) return;
    if (homeOnly()) {
      nav.innerHTML = '<a class="ggp-nav-all" href="' + esc(withLang(CP)) + '" title="GeezerGeek Pilot Apps">' + GRID + '<span>' + L('All Apps', 'Todas las apps') + '</span></a>';
      return;
    }
    var tPrev = L('Previous app', 'App anterior') + ' (' + KEY + '[): ' + prev.name;
    var tNext = L('Next app', 'App siguiente') + ' (' + KEY + ']): ' + next.name;
    nav.innerHTML =
      '<a class="ggp-nav-arrow" href="' + esc(prev.url) + '" title="' + esc(tPrev) + '" aria-label="' + esc(tPrev) + '">&lsaquo;</a>' +
      '<a class="ggp-nav-all" href="' + esc(withLang(CP)) + '" title="GeezerGeek Pilot Apps">' + GRID + '<span>' + L('All Apps', 'Todas las apps') + '</span></a>' +
      '<a class="ggp-nav-arrow" href="' + esc(next.url) + '" title="' + esc(tNext) + '" aria-label="' + esc(tNext) + '">&rsaquo;</a>' +
      // v1.4: full screen has no browser Reload, so the row gets one
      (HOME && onCP ? '<a class="ggp-nav-reload" href="#" title="' + L('Reload', 'Recargar') + '" aria-label="' + L('Reload', 'Recargar') + '">' +
        '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 11a8 8 0 1 0-2.3 6.3"/><path d="M20 4v7h-7"/></svg></a>' : '');
    var rl = nav.querySelector('.ggp-nav-reload');
    if (rl) rl.addEventListener('click', function (e) { e.preventDefault(); location.reload(); });
    // Line the row up with the title under it (apps indent their title rows differently).
    var row = nav.parentElement, below = row && row.classList.contains('ggp-nav-row') ? row.nextElementSibling : null;
    if (below) {
      var cs = getComputedStyle(below);
      row.style.paddingLeft = cs.paddingLeft; row.style.paddingRight = cs.paddingRight;
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', render); else render();

  // v1.7: in full screen, a link from one app to another that is also served here stays full screen (GA Accident Stats <-> Tracking)
  if (HOME && onCP) document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href^="https://"]');
    if (!a || a.target === '_blank' || a.dataset.ggpOut || e.defaultPrevented || e.metaKey || e.ctrlKey) return;
    var m = /^([a-z0-9-]+)\.netlify\.app$/.exec(a.hostname), to = m && PATHS[m[1]];
    if (!to || a.pathname !== '/') return;
    e.preventDefault(); location.href = to + a.search + a.hash;
  });

  // ---- keyboard: Cmd-[ / Cmd-] on a Mac (Ctrl-[ / Ctrl-] elsewhere) = previous / next app ----
  // Takes over the browser's own Back / Forward for that key on these pages (the Back button still works).
  // e.code, so it's the [ ] keys wherever they sit on the keyboard layout.
  document.addEventListener('keydown', function (e) {
    if (e.code !== 'BracketLeft' && e.code !== 'BracketRight') return;
    if (!(MAC ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey) || e.altKey || e.shiftKey) return;
    if (!document.getElementById('ggpNav') || homeOnly() || e.defaultPrevented) return;   // pages without the nav row keep the browser's keys
    e.preventDefault();
    location.href = (e.code === 'BracketLeft' ? prev : next).url;
  }, true);

  // ---- swipe left / right on touch screens ----
  if (!('ontouchstart' in window) && !(navigator.maxTouchPoints > 0)) return;

  // Where a horizontal swipe belongs to the page, not to us.
  var NOSWIPE = 'input, textarea, select, [contenteditable=""], [contenteditable="true"], canvas, video, iframe, ' +
                '.leaflet-container, .maplibregl-map, .mapboxgl-map, [data-ggp-noswipe], dialog[open]';
  function blocked(el) {
    if (!el || !el.closest) return false;
    if (el.closest(NOSWIPE)) return true;
    for (var e = el; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
      var cs = getComputedStyle(e);
      if (cs.position === 'fixed') return true;                                  // pop-ups, full-screen panels
      if (/(auto|scroll)/.test(cs.overflowX) && e.scrollWidth > e.clientWidth + 2) return true;  // sideways scroller
    }
    return false;
  }

  var EDGE = 24;          // leave the screen edges to the browser's own back/forward swipe
  var sx = 0, sy = 0, t0 = 0, dx = 0, track = false, decided = false, horiz = false, peek = null;

  function showPeek(dir) {   // dir: -1 = next (finger moving left), +1 = previous (finger moving right)
    var dest = dir < 0 ? next : prev;
    if (!peek) { peek = document.createElement('div'); peek.className = 'ggp-nav-peek'; peek.setAttribute('aria-hidden', 'true'); document.body.appendChild(peek); }
    peek.className = 'ggp-nav-peek ' + (dir < 0 ? 'r' : 'l');
    peek.innerHTML = '<small>' + (dir < 0 ? L('Next app', 'App siguiente') + ' &rsaquo;' : '&lsaquo; ' + L('Previous app', 'App anterior')) + '</small>' + esc(dest.name);
  }
  function hidePeek() { if (peek) { peek.style.opacity = '0'; peek.classList.remove('go'); } }
  function threshold() { return Math.min(130, window.innerWidth * 0.3); }

  document.addEventListener('touchstart', function (e) {
    track = false;
    if (e.touches.length !== 1 || homeOnly()) return;
    var t = e.touches[0];
    if (t.clientX < EDGE || t.clientX > window.innerWidth - EDGE) return;
    if (blocked(e.target)) return;
    var sel = window.getSelection && window.getSelection();
    if (sel && !sel.isCollapsed) return;
    sx = t.clientX; sy = t.clientY; t0 = Date.now(); dx = 0;
    track = true; decided = false; horiz = false;
  }, { passive: true });

  document.addEventListener('touchmove', function (e) {
    if (!track) return;
    if (e.touches.length !== 1) { track = false; hidePeek(); return; }
    var t = e.touches[0], ddx = t.clientX - sx, ddy = t.clientY - sy;
    if (!decided) {
      if (Math.abs(ddx) < 12 && Math.abs(ddy) < 12) return;
      decided = true;
      horiz = Math.abs(ddx) > Math.abs(ddy) * 1.8;   // clearly sideways, or it's a scroll
      if (!horiz) { track = false; return; }
    }
    dx = ddx;
    showPeek(dx < 0 ? -1 : 1);
    var p = Math.min(1, Math.abs(dx) / threshold());
    peek.style.opacity = String(0.25 + 0.75 * p);
    var off = (1 - p) * 60;
    peek.style.transform = 'translateY(-50%) translateX(' + (dx < 0 ? off : -off) + 'px)';
    peek.classList.toggle('go', p >= 1);
  }, { passive: true });

  function end() {
    if (!track) return;
    track = false;
    if (horiz && Math.abs(dx) >= threshold() && Date.now() - t0 < 1500) {
      var dest = dx < 0 ? next : prev;
      peek.classList.add('go');
      location.href = dest.url;
      return;
    }
    hidePeek();
  }
  document.addEventListener('touchend', end, { passive: true });
  document.addEventListener('touchcancel', function () { track = false; hidePeek(); }, { passive: true });
  // Coming back with the browser's Back button can restore this page from cache with the peek still showing.
  window.addEventListener('pageshow', function () { track = false; hidePeek(); });
})();
