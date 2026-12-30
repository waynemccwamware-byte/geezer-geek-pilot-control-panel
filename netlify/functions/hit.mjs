// /api/hit — where-from counts for every GeezerGeek Pilot app (Control Panel v1.53, footer v1.21, 13-Dec-2026).
//
// Wayne (13-Dec-2026): unique visitors by geography, plus other useful parameters, with previews, test copies and
// automated browsers left out. Tally keeps counting opens and IP-based visitors as before; this adds the "where from".
//
// POST (from the shared footer, as text/plain so the browser sends it without a CORS preflight):
//   {app, ev, vid, fresh, dev, hs, ref, es}
//   app   Netlify site name of the page (must match the request's Origin)
//   vid   random 16-hex id this browser keeps for this app (localStorage 'ggp-vid'); only a hash of it is stored
//   fresh 1 when that id was just made, i.e. the first open of this app in this browser
//   dev   phone | tablet | desktop     hs  1 = opened from a Home Screen icon     es  1 = page in Spanish
//   ref   referring page's host name ('' = typed, bookmark or an app that sends none)
//   Where from comes from Netlify's own geolocation of the request (context.geo: country, state/region, city).
//   No IP address, no raw id and no full referrer URL is stored.
//
// GET ?op=summary&days=30[&app=<site>]   totals and breakdowns for the Open Counts page
// GET ?op=health                         for the nightly service check
//
// Storage (Netlify Blobs, store ggp-visits): one empty blob per open whose KEY holds the fields, so a day can be read
// with list calls alone and two opens at the same moment can't overwrite each other:
//   e-YYYY-MM-DD.<app>.<cc>.<sub>.<subName>.<city>.<dev>.<hs>.<ref>.<es>.<fresh>.<vh>.<ex>.<ev>.<rand>   (Pacific day)
// ev: '' = an open; share-sheet / share-copy / share-email / share-cancel = how a tap on a Share pill ended (Wayne,
// 13-Dec-2026: count shares of the Control Panel link).
// A finished day is folded once into sum1-YYYY-MM-DD (rows with counts); the per-open blobs stay as the record.
// `ex` marks opens kept out of every number: preview (deploy/branch preview or a page off a production site),
// bot (headless browser or crawler user agent), unknown (not one of the apps). The footer already skips previews,
// test copies and automated browsers, so these are the few that get through.
// A request to a preview of this site (host with --) writes to ggp-visits-test instead, so trying a preview
// never touches the real numbers.
// Dependency-free Blobs client as in Tracking Piston GA Accidents (App Conventions §1: no npm, no build step).

const APPS = ['geezer-geek-pilot-control-panel', 'claude-foreflight-primer', 'piston-ga-stats', 'tracking-piston-ga-accidents',
  'weather-history-probability', 'digital-autopilots-quiz', 'tec-route-lookup', 'clearance-delivery', 'atc-chair-fly-trainer',
  'days-flight-schedule', 'fuel-to-add', 'airfield-kml-builder', 'calibrating-plan-to-actual', 'emergency-airstrips-mexico',
  'fly-the-route', 'fly-the-approach-at-any-airport', 'checklist-outside-usa'];
// v1.62: apps also served under the Control Panel's address (full screen from a Home Screen icon) send its Origin
const CP_HOST = 'geezer-geek-pilot-control-panel.netlify.app';
const FULL_SCREEN = ['airfield-kml-builder', 'fly-the-approach-at-any-airport', 'fly-the-route', 'emergency-airstrips-mexico',
  'piston-ga-stats', 'weather-history-probability', 'digital-autopilots-quiz', 'claude-foreflight-primer', 'tec-route-lookup', 'fuel-to-add', 'atc-chair-fly-trainer', 'clearance-delivery', 'tracking-piston-ga-accidents', 'days-flight-schedule', 'calibrating-plan-to-actual', 'checklist-outside-usa'];
const START_DAY = '2026-12-13';   // first day of where-from counting
const TZ = 'America/Los_Angeles';
const BOT_RE = /HeadlessChrome|Headless|bot\b|bot\/|crawler|spider|slurp|Lighthouse|PhantomJS|Playwright|Puppeteer|Selenium|facebookexternalhit|WhatsApp|Twitterbot|Slackbot|Discordbot|TelegramBot|Applebot|bingpreview|curl\/|python-requests|Go-http-client|node-fetch|axios|wget/i;

// ---------------------------------------------------------------- Blobs (no npm)
function blobsContext() {
  const raw = globalThis.netlifyBlobsContext
    || (globalThis.Netlify && globalThis.Netlify.env && globalThis.Netlify.env.get('NETLIFY_BLOBS_CONTEXT'))
    || (typeof process !== 'undefined' && process.env ? process.env.NETLIFY_BLOBS_CONTEXT : '');
  if (typeof raw !== 'string' || !raw) return {};
  try { return JSON.parse(Buffer.from(raw, 'base64').toString('utf8')); } catch (e) { return {}; }
}
function blobs(context, store) {
  const ctx = blobsContext();
  if (!ctx.siteID && context && context.site && context.site.id) ctx.siteID = context.site.id;
  const ok = !!(ctx.siteID && ctx.token && ctx.edgeURL);
  const base = () => ctx.uncachedEdgeURL || ctx.edgeURL;
  const auth = { authorization: `Bearer ${ctx.token}` };
  const url = key => new URL(`/${ctx.siteID}/${store}/${encodeURIComponent(key)}`, base()).toString();
  return {
    ok,
    async get(key) {
      const r = await fetch(url(key), { headers: auth });
      if (r.status === 404) return null;
      if (!r.ok) throw new Error(`Blobs GET ${key}: HTTP ${r.status}`);
      const t = await r.text();
      try { return JSON.parse(t); } catch (e) { return null; }
    },
    async set(key, value) {
      const r = await fetch(url(key), { method: 'PUT', headers: { ...auth, 'content-type': 'text/plain' }, body: JSON.stringify(value) });
      if (!r.ok) throw new Error(`Blobs PUT ${key}: HTTP ${r.status}`);
    },
    // List protocol read from @netlify/blobs v10 dist/main.cjs (Store#getListIterator): GET /<site>/<store>?prefix=&cursor=
    // -> {blobs:[{key, etag}], directories, next_cursor}; 404 = nothing there.
    async keys(prefix) {
      const out = [];
      let cursor = null;
      for (let page = 0; page < 50; page++) {
        const u = new URL(`/${ctx.siteID}/${store}`, base());
        u.searchParams.set('prefix', prefix);
        if (cursor) u.searchParams.set('cursor', cursor);
        const r = await fetch(u.toString(), { headers: auth });
        if (r.status === 404 || r.status === 204) break;
        if (!r.ok) throw new Error(`Blobs list ${prefix}: HTTP ${r.status}`);
        const d = await r.json();
        (d.blobs || []).forEach(b => b && b.key && out.push(b.key));
        if (!d.next_cursor) break;
        cursor = d.next_cursor;
      }
      return out;
    },
  };
}

// ---------------------------------------------------------------- helpers
// Field encoding for keys: only [A-Za-z0-9_] survive, so '.' can separate fields and '-' can sit in the prefix.
const enc = v => encodeURIComponent(String(v == null ? '' : v)).replace(/[!'()*._~-]/g, c => '%' + c.charCodeAt(0).toString(16).toUpperCase()).replace(/%/g, '_');
const dec = s => { try { return decodeURIComponent(s.replace(/_/g, '%')); } catch (e) { return ''; } };
const FIELDS = ['app', 'cc', 'sub', 'subName', 'city', 'dev', 'hs', 'ref', 'es', 'fresh', 'vh', 'ex', 'ev'];
const EVENTS = ['', 'share-sheet', 'share-copy', 'share-email', 'share-cancel'];
const sha = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const dayOf = (d = new Date()) => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(d).map(x => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}`;
};
const addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const json = (obj, status = 200, extra = {}) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'access-control-allow-origin': '*', ...extra } });
const clip = (s, n) => String(s || '').slice(0, n);

function refClass(host) {
  let h = String(host || '').toLowerCase().replace(/[^a-z0-9.-]/g, '');
  if (!h) return 'direct';
  h = h.replace(/^(www|m|l|lm|mobile|mbasic)\./, '');
  const site = h.endsWith('.netlify.app') ? h.slice(0, -12).replace(/^[a-z0-9-]+--/, '') : '';
  if (site && APPS.includes(site)) return 'ggp';
  if (/(^|\.)(facebook\.com|fb\.com|fb\.me|messenger\.com)$/.test(h)) return 'facebook';
  if (/(^|\.)(youtube\.com|youtu\.be)$/.test(h)) return 'youtube';
  if (/(^|\.)google\.[a-z.]+$/.test(h)) return 'google';
  if (/(^|\.)(bing\.com|duckduckgo\.com|search\.yahoo\.com|yahoo\.com|ecosia\.org|search\.brave\.com)$/.test(h)) return 'search';
  if (/(^|\.)(t\.co|x\.com|twitter\.com)$/.test(h)) return 'x';
  if (/(^|\.)(instagram\.com|linkedin\.com|lnkd\.in|reddit\.com)$/.test(h)) return h.split('.').slice(-2)[0];
  if (/(^|\.)(claude\.ai|chatgpt\.com|openai\.com|perplexity\.ai|gemini\.google\.com)$/.test(h)) return 'ai';
  return clip(h, 60);
}

// ---------------------------------------------------------------- record one open
async function record(req, context) {
  const reqHost = new URL(req.url).host;
  const test = reqHost.includes('--');
  const store = blobs(context, test ? 'ggp-visits-test' : 'ggp-visits');
  if (!store.ok) return new Response(null, { status: 204, headers: { 'access-control-allow-origin': '*' } });

  let b = {};
  try { const t = await req.text(); if (t.length < 2000) b = JSON.parse(t) || {}; } catch (e) { b = {}; }
  const ua = req.headers.get('user-agent') || '';
  const origin = req.headers.get('origin') || '';
  let oHost = ''; try { oHost = new URL(origin).hostname; } catch (e) {}
  const app = String(b.app || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 60);

  let ex = '';
  if (!APPS.includes(app)) ex = 'unknown';
  else if (BOT_RE.test(ua) || !ua) ex = 'bot';
  else if (test) { if (oHost !== reqHost) ex = 'preview'; }              // a test hit must come from this preview itself
  else if (oHost !== `${app}.netlify.app` && !(oHost === CP_HOST && FULL_SCREEN.includes(app))) ex = 'preview';                // deploy/branch previews, local copies, other sites

  const geo = (context && context.geo) || {};
  const cc = clip(geo.country && geo.country.code, 2).toUpperCase();
  const sub = clip(geo.subdivision && geo.subdivision.code, 8);
  const subName = clip(geo.subdivision && geo.subdivision.name, 40);
  const city = clip(geo.city, 40);
  const dev = ['phone', 'tablet', 'desktop'].includes(b.dev) ? b.dev : '';
  const vid = /^[0-9a-f]{16}$/.test(b.vid || '') ? b.vid : '';
  let vh;
  if (vid) vh = 'b' + (await sha('ggp-vid:' + vid)).slice(0, 11);
  else {
    // No storage in this browser: fall back to address + browser, hashed with a salt that changes each month,
    // so it can't be turned back into an address or followed from one month to the next.
    const month = dayOf().slice(0, 7);
    let salt = await store.get(`salt-${month}`).catch(() => null);
    if (!salt || !salt.s) { salt = { s: crypto.randomUUID() }; await store.set(`salt-${month}`, salt).catch(() => {}); }
    vh = 'i' + (await sha(`${salt.s}|${context.ip || ''}|${ua}`)).slice(0, 11);
  }
  const f = { app: ex === 'unknown' ? 'other' : app, cc, sub, subName, city, dev, hs: b.hs ? 1 : 0, ref: refClass(b.ref), es: b.es ? 1 : 0, fresh: b.fresh ? 1 : 0, vh, ex, ev: EVENTS.includes(b.ev) ? b.ev : '' };
  const rand = crypto.randomUUID().replace(/-/g, '').slice(0, 10);
  const key = `e-${dayOf()}.` + FIELDS.map(k => enc(f[k])).join('.') + '.' + rand;
  try { await store.set(key, 1); } catch (e) { /* never matters to the app */ }
  return new Response(null, { status: 204, headers: { 'access-control-allow-origin': '*' } });
}

// ---------------------------------------------------------------- read
function parseKey(k) {
  const parts = k.split('.');
  if (parts.length < FIELDS.length + 2) return null;
  const row = { day: parts[0].slice(2) };
  FIELDS.forEach((name, i) => { row[name] = dec(parts[i + 1]); });
  return row;
}
const rowKey = r => FIELDS.map(k => r[k]).join('\u0001');

async function dayRows(store, day, today) {
  if (day < today) {
    const s = await store.get(`sum1-${day}`).catch(() => null);
    if (s && Array.isArray(s.rows)) return s.rows.map(a => { const r = { day }; FIELDS.forEach((k, i) => { r[k] = a[i]; }); r.n = a[FIELDS.length]; return r; });
  }
  const keys = await store.keys(`e-${day}.`);
  const m = new Map();
  keys.forEach(k => { const r = parseKey(k); if (!r) return; const id = rowKey(r); const x = m.get(id); if (x) x.n++; else { r.n = 1; m.set(id, r); } });
  const rows = [...m.values()];
  if (day < today) await store.set(`sum1-${day}`, { rows: rows.map(r => [...FIELDS.map(k => r[k]), r.n]), at: new Date().toISOString() }).catch(() => {});
  return rows;
}

function tallyBy(rows, keyFn, extra) {
  const m = new Map();
  rows.forEach(r => {
    const k = keyFn(r); if (k == null) return;
    let x = m.get(k);
    if (!x) { x = { key: k, opens: 0, v: new Set(), ...(extra ? extra(r) : {}) }; m.set(k, x); }
    x.opens += r.n; x.v.add(r.vh);
  });
  return [...m.values()].map(x => { x.visitors = x.v.size; delete x.v; return x; })
    .sort((a, b) => b.visitors - a.visitors || b.opens - a.opens);
}

async function summary(url, context) {
  const test = url.host.includes('--');
  const store = blobs(context, test ? 'ggp-visits-test' : 'ggp-visits');
  if (!store.ok) return json({ error: 'storage unavailable' }, 503);
  const days = Math.max(1, Math.min(366, parseInt(url.searchParams.get('days'), 10) || 30));
  const app = url.searchParams.get('app') || '';
  const today = dayOf();
  let from = addDays(today, -(days - 1));
  if (from < START_DAY) from = START_DAY;
  const list = [];
  for (let d = from; d <= today; d = addDays(d, 1)) list.push(d);
  const perDay = await Promise.all(list.map(d => dayRows(store, d, today)));
  const every = perDay.flat();
  const all = every.filter(r => !r.ev);                                   // opens
  const shareRows = every.filter(r => r.ev && !r.ex && (!app || r.app === app));
  const kept = all.filter(r => !r.ex && (!app || r.app === app));
  const excluded = {};
  every.filter(r => r.ex && (!app || r.app === app)).forEach(r => { excluded[r.ex] = (excluded[r.ex] || 0) + r.n; });

  const v = new Set(kept.map(r => r.vh));
  const pct = (rows, pred) => rows.filter(pred).reduce((s, r) => s + r.n, 0);
  const opens = kept.reduce((s, r) => s + r.n, 0);
  return json({
    from, to: today, startDay: START_DAY, app: app || null, test,
    opens, visitors: v.size,
    firstOpens: pct(kept, r => r.fresh === '1' || r.fresh === 1),
    countries: tallyBy(kept, r => r.cc || '??'),
    regions: tallyBy(kept.filter(r => r.cc === 'US' || r.cc === 'MX' || r.cc === 'CA'), r => `${r.cc}-${r.sub || '?'}`, r => ({ cc: r.cc, sub: r.sub, name: r.subName })),
    cities: tallyBy(kept.filter(r => r.city), r => `${r.cc}|${r.sub}|${r.city}`, r => ({ cc: r.cc, sub: r.sub, city: r.city })).slice(0, 40),
    devices: tallyBy(kept, r => r.dev || 'unknown'),
    homeScreen: tallyBy(kept, r => (r.hs === '1' || r.hs === 1) ? 'home' : 'browser'),
    refs: tallyBy(kept, r => r.ref || 'direct'),
    lang: tallyBy(kept, r => (r.es === '1' || r.es === 1) ? 'es' : 'en'),
    apps: tallyBy(all.filter(r => !r.ex), r => r.app),
    shares: {
      outcomes: tallyBy(shareRows, r => r.ev.replace('share-', '')),
      byApp: tallyBy(shareRows.filter(r => r.ev !== 'share-cancel'), r => r.app),
    },
    byDay: list.map((d, i) => { const rs = perDay[i].filter(r => !r.ev && !r.ex && (!app || r.app === app)); return { day: d, opens: rs.reduce((s, r) => s + r.n, 0), visitors: new Set(rs.map(r => r.vh)).size }; }),
    excluded,
  });
}

export default async (req, context) => {
  const url = new URL(req.url);
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'GET, POST', 'access-control-allow-headers': 'content-type' } });
  try {
    if (req.method === 'POST') return await record(req, context);
    const op = url.searchParams.get('op') || 'summary';
    if (op === 'health') {
      const store = blobs(context, url.host.includes('--') ? 'ggp-visits-test' : 'ggp-visits');
      let n = null;
      if (store.ok) n = (await store.keys(`e-${dayOf()}.`)).length;
      return json({ ok: store.ok, today: dayOf(), opensToday: n });
    }
    if (op === 'summary') return await summary(url, context);
    return json({ error: 'unknown op' }, 400);
  } catch (e) {
    return json({ error: String(e && e.message || e) }, 500);
  }
};

export const config = { path: '/api/hit' };
