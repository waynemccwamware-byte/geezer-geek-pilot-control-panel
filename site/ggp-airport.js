/* GeezerGeek Pilot shared airport entry (App Conventions §3j), v1.3, 28-Dec-2026
 * v1.3 (28-Dec-2026, Wayne, Mexican Airstrips: CPQ was listed twice and "CPQ" opened OurAirports' copy, which has no runway):
 *   OurAirports' copy of an AFAC airstrip (Mexican, no ICAO code, its local code = an AFAC designator, within 25 km) is listed
 *   as the AFAC airstrip, once, also when its OurAirports code (MX-1366) is typed. lookup() of those codes gives the AFAC row.
 * v1.2 (17-Dec-2026, Wayne, iPhone from a Gmail link, Fly the Approach: the list of matches sat well above the field): the list
 *   is placed in page coordinates (position:absolute, the field's place plus the page scroll), not fixed to the window. On an
 *   iPhone the keyboard shifts the visible part of the page without telling a fixed element, so a fixed list drifted off the
 *   field; a list in the page moves with the field. Also re-placed when the visible area moves (visualViewport).
 * v1.1 (13-Dec-2026, Wayne): a clear (×) button inside the right end of every airport field while it has text
 *
 * The ONE copy, served by the Control Panel at
 *   https://geezer-geek-pilot-control-panel.netlify.app/ggp-airport.js
 * with its data functions on the same site (netlify/functions/apt-*.js, CORS open). Apps don't copy it: they load it,
 * like ggp-nav.js, so every airport field in every app finds the same airports, ranks them the same way and behaves the same.
 *
 * Sources (all public; verified 10-13-Dec-2026):
 *   FAA ADDS US_Airport (US public-use airports, with instrument approaches), straight from the FAA's server, or through
 *     apt-faa if the browser is refused
 *   openAIP (Canada; daily export files, CC BY-NC 4.0) through apt-oaip
 *   OurAirports (every airport in the world, private US airstrips too; public domain) through apt-oa
 *   AFAC's official list of Mexican aerodromes (gob.mx) through apt-afac; its airstrips go in as XSQA (the X-prefixed ident
 *     of the Mexican Airstrips ForeFlight pack); SQA or XSQA typed both find them
 * Rules: an ident typed exactly comes first (ICAO, FAA, private, OurAirports codes like MX-0007, AFAC designators); then a
 * name or city that starts with the words; then the rest. US, Canada and Mexico before the rest of the world; FAA, then
 * openAIP, then AFAC, then OurAirports. Mexican fields without an ICAO code come from AFAC, not OurAirports (unless their
 * OurAirports code is typed exactly).
 *
 * Use:
 *   <script src="https://geezer-geek-pilot-control-panel.netlify.app/ggp-airport.js?v=1"></script>
 *   GGPAirport.attach(inputEl, {
 *     label: 'Origin airport',            // placeholder and aria-label (no "name"/"ident": password managers read those)
 *     get: () => code,                    // the airport the app has now (a leftover name goes back to it)
 *     set: (code, row) => { ... },        // a pick, an ident typed and left, or a cleared field; row = the match or null
 *     filter: row => true,                // optional: only these (TEC Route Lookup: airports with TEC routes)
 *     afac: false,                        // optional: no AFAC airstrips (an app that can't use them); Mexican fields then from OurAirports
 *     placeholder: 'KSBA, LFLJ, Loreto…', // optional: examples in place of the label (still nothing like "name"/"ident")
 *     lang: 'es',                         // optional: the list's own few words in Spanish
 *     extra: async text => [rows],        // optional: the app's own matches, listed first (same row shape)
 *   });
 *   GGPAirport.search(text, opts) -> Promise<rows>;  GGPAirport.lookup(code) -> Promise<row|null>;  GGPAirport.afac() -> Promise<AFAC rows>
 * Row: { code, name, city, st, country (ISO 2), lat, lon, src: 'FAA'|'openAIP'|'AFAC'|'OurAirports', iap, priv, type }
 *
 * Behaviour (Wayne, 13-Dec-2026: "act like Fly the Route"): text stays as typed (no forced capitals); one list of idents and
 * names, under the field; arrows / Enter / Tab / Escape; the app's airport changes only on a pick, on Enter, or on leaving the
 * field (an ident is kept, words go back to the airport it had); the field's text is selected when it's entered, so typing
 * replaces it; nothing a password manager takes for a login or contact field.
 * Clear button (v1.1): an × inside the right end of the field whenever it holds text. A tap empties the field and puts the
 * cursor in it (keyboard up), exactly as if the text had been deleted: type a new airport, or leave it empty to clear the
 * app's airport. It is an absolutely placed sibling of the input, so it never changes an app's layout.
 */
(function () {
  if (window.GGPAirport) return;
  const me = document.currentScript && document.currentScript.src;
  const BASE = me ? new URL(me).origin : 'https://geezer-geek-pilot-control-panel.netlify.app';
  const FN = (f, p) => BASE + '/.netlify/functions/' + f + '?' + new URLSearchParams(p).toString();
  const ADDS = 'https://services6.arcgis.com/ssFJjBXIUyZDrSYZ/arcgis/rest/services/';
  const NA = { US: 1, CA: 1, MX: 1 };
  const fold = t => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase();
  const tc = t => String(t || '').toLowerCase().replace(/(^|[\s\-\/(.'])([a-z])/g, (m, a, b) => a + b.toUpperCase());
  const tfetch = (url, ms = 20000) => { const c = new AbortController(), t = setTimeout(() => c.abort(), ms);
    return fetch(url, { signal: c.signal }).finally(() => clearTimeout(t)); };
  const json = async (url, ms) => { const r = await tfetch(url, ms); if (!r.ok) throw new Error(r.status); return r.json(); };

  // ---------- sources ----------
  let faaProxy = false, faaFailed = false;
  // The FAA's ArcGIS service has a shared per-minute quota (it answered "Too many requests" 10 and 13-Dec-2026). Then the
  // FAA part of a search is skipped (OurAirports has the same US airports) and that search isn't cached.
  async function adds(params){
    const qs = new URLSearchParams(Object.assign({ f: 'geojson', outSR: '4326' }, params)).toString();
    for (let k = 0; k < 3; k++){
      try {
        const j = faaProxy ? await json(FN('apt-faa', { svc: 'US_Airport' }) + '&' + qs) : await json(ADDS + 'US_Airport/FeatureServer/0/query?' + qs, 15000);
        if (!j.error) return j;
      } catch (e){ if (!faaProxy && !(e && e.name === 'AbortError')){ faaProxy = true; k--; continue; } }
      await new Promise(ok => setTimeout(ok, 800 * (k + 1)));
    }
    faaFailed = true;
    return { features: [] };
  }
  const FAA_FIELDS = 'IDENT,ICAO_ID,NAME,SERVCITY,STATE,PRIVATEUSE,TYPE_CODE,IAPEXISTS';
  const PUBLIC = "PRIVATEUSE = 0 AND TYPE_CODE = 'AD' AND OPERSTATUS = 'OPERATIONAL'";
  const sq = t => t.replace(/'/g, "''");
  const faaRow = f => { const q = f.properties || {}, g = f.geometry && f.geometry.coordinates;
    return { code: q.ICAO_ID || q.IDENT, icao: q.ICAO_ID || '', ident: q.IDENT, name: tc(q.NAME), city: tc(q.SERVCITY), st: q.STATE || '', country: 'US',
      lat: g ? g[1] : null, lon: g ? g[0] : null, iap: +q.IAPEXISTS === 1, priv: +q.PRIVATEUSE === 1, type: q.TYPE_CODE, src: 'FAA' }; };
  async function faa(T, isCode, words){
    const lid = T.length === 4 && T[0] === 'K' ? T.slice(1) : T;
    const like = words.map(w => `(UPPER(NAME) LIKE '%${sq(w)}%' OR UPPER(SERVCITY) LIKE '%${sq(w)}%')`).join(' AND ');
    const fuzzy = (like ? `(${like})` : '1=0') + (isCode ? ` OR ICAO_ID LIKE '${sq(T)}%' OR IDENT LIKE '${sq(T)}%'` : '');
    const jobs = [adds({ where: `(${fuzzy}) AND ${PUBLIC}`, outFields: FAA_FIELDS, resultRecordCount: 40 })];
    if (isCode) jobs.push(adds({ where: `ICAO_ID = '${sq(T)}' OR IDENT = '${sq(lid)}'`, outFields: FAA_FIELDS }));   // private ones too, by exact code
    const r = await Promise.all(jobs);
    return [...(r[1] ? r[1].features : []), ...r[0].features].map(faaRow);
  }
  const oaipRow = f => { const p = f.properties || {}, g = f.geometry && f.geometry.coordinates;
    return { code: p.icaoCode || p.identifier || '', icao: p.icaoCode || '', ident: p.iataCode || '', name: tc(p.name), city: '', st: '', country: p.country || 'CA',
      lat: g ? g[1] : null, lon: g ? g[0] : null, priv: !!p.private, src: 'openAIP' }; };
  async function oaip(T){ try { return ((await json(FN('apt-oaip', { f: 'ca_apt', q: T }))).features || []).map(oaipRow).filter(r => r.code); } catch (e){ return []; } }
  const oaRow = a => ({ code: a.icao || a.local || a.gps || a.ident, icao: /^[A-Z]{4}$/.test(a.icao || '') ? a.icao : '', ident: a.ident, name: a.name,
    city: a.muni || '', st: '', country: a.country, lat: a.lat, lon: a.lon, type: a.type, src: 'OurAirports' });
  async function oaName(q){ try { return ((await json(FN('apt-oa', { q, v: 2 }))).rows || []).map(oaRow); } catch (e){ return []; } }
  async function oaId(id){ try { const d = await json(FN('apt-oa', { id, v: 2 })); return d && d.found && d.airport ? [Object.assign(oaRow(d.airport), { exactOA: true })] : []; } catch (e){ return []; } }
  let afacP = null;
  function afac(){
    return afacP || (afacP = json(FN('apt-afac', {}), 40000).then(d => (d.rows || []).map(r => {
      const des = r[0].replace(/^X(?=[A-Z0-9]{3}$)/, '');
      return { code: 'X' + des, des, name: tc(r[1]), city: tc(r[2]), st: tc(r[3]), country: 'MX', lat: r[4], lon: r[5], src: 'AFAC',
        t: fold(r[1] + ' ' + r[2] + ' ' + r[3]) };
    })).catch(e => { afacP = null; return []; }));
  }

  const near = (a, b) => a.lat != null && Math.hypot(a.lat - b.lat, (a.lon - b.lon) * Math.cos(a.lat * Math.PI / 180)) < 0.225;   // 25 km

  // ---------- search ----------
  const cache = new Map();
  async function search(text, opts){
    opts = opts || {};
    const T = fold(text).replace(/[^A-Z0-9 \-.']/g, ' ').replace(/\s+/g, ' ').trim();
    if (T.length < 2) return [];
    const noAfac = opts.afac === false, key = (noAfac ? '!' : '') + T;
    let all = cache.get(key);
    if (!all){
      faaFailed = false;
      const isCode = /^[A-Z0-9-]{2,8}$/.test(T), letters = (T.match(/[A-Z]/g) || []).length;
      const words = T.split(' ').filter(w => w.length > 1 || T.length <= 2).slice(0, 4);
      const des = T.replace(/^X(?=[A-Z0-9]{3}$)/, '');
      const [f, c, oi, on, af] = await Promise.all([
        faa(T, isCode, words).catch(() => []),
        T.length >= 3 ? oaip(T) : [],
        isCode && T.length >= 3 ? oaId(T) : [],
        letters >= 3 ? oaName(T) : [],
        T.length >= 3 && !noAfac ? afac() : [],
      ]);
      const afCode = isCode ? af.filter(r => r.des === des) : [];
      const afName = letters >= 3 ? af.filter(r => words.every(w => r.t.includes(w))).slice(0, 30) : [];
      // v1.3: OurAirports' copies of AFAC airstrips become the AFAC row (alias: the codes OurAirports has for it)
      const twin = r => r.country === 'MX' && !r.icao && r.lat != null && af.find(x => x.des === String(r.code).toUpperCase() && near(x, r));
      const tw = []; oi.forEach(r => { const x = twin(r); if (x) tw.push(Object.assign({}, x, { alias: [r.ident, r.code] })); });
      const oa = [...oi.filter(r => !twin(r)), ...on].filter(r => noAfac || r.exactOA || r.country !== 'MX' || r.icao);   // Mexican non-ICAO fields: AFAC's
      const rows = [], seen = new Set();
      // the same airport from two sources is listed once; two airports that only share a code (local codes repeat from
      // country to country: SQA is a Mexican field's and Santa Ynez's IATA code) both stay, so keys are per country
      const keys = r => [r.code, r.icao, r.src === 'OurAirports' ? 'OA:' + r.ident : r.ident, r.country === 'US' && /^K[A-Z0-9]{3}$/.test(r.code || '') ? r.code.slice(1) : '',
        r.country === 'US' && /^[A-Z0-9]{3}$/.test(r.code || '') ? 'K' + r.code : ''].filter(Boolean).map(k => (r.country || '') + ':' + k);
      [...f, ...c, ...tw, ...afCode, ...afName, ...oa].forEach(r => { if (!r.code || keys(r).some(k => seen.has(k))) return; keys(r).forEach(k => seen.add(k)); rows.push(r); });
      const exact = r => r.code === T || r.ident === T || r.icao === T || (r.src === 'AFAC' && (r.des === des || (r.alias && r.alias.includes(T)))) || (r.exactOA && r.code === T);
      const SRC = { FAA: 0, openAIP: 1, AFAC: 1.5, OurAirports: 2 };
      // how much of an airport: FAA by instrument approach; OurAirports by its type (large, medium, small; heliports,
      // seaplane bases and closed fields last), so Brown Field Municipal (KSDM) comes before private strips called Brown Field
      const OAT = { large_airport: 0, medium_airport: 1, small_airport: 4, seaplane_base: 8, balloonport: 8, heliport: 10, closed: 12 };
      const size = r => r.src === 'FAA' ? (r.iap ? 0 : 3) : r.src === 'OurAirports' ? (OAT[r.type] != null ? OAT[r.type] : 6) : 4;
      const score = r => (exact(r) ? 0 : 100) + (fold(r.name).startsWith(T) || fold(r.city).startsWith(T) ? 0 : 10) + (NA[r.country] ? 0 : 20) + size(r) + SRC[r.src];
      // a 3-letter AFAC designator typed (SQA) puts the airstrip ahead of an airport that only shares it as another code
      rows.sort((a, b) => score(a) - score(b) || String(a.name).localeCompare(String(b.name)));
      all = rows.slice(0, 30);
      if (!faaFailed) cache.set(key, all);
    }
    return (opts.filter ? all.filter(opts.filter) : all).slice(0, opts.max || 12);
  }
  async function lookup(code){
    const C = fold(code).trim(); if (!C) return null;
    const rows = await search(C);
    const des = C.replace(/^X(?=[A-Z0-9]{3}$)/, '');
    return rows.find(r => r.code === C || r.icao === C || r.ident === C || (r.src === 'AFAC' && 'X' + des === r.code && /^X/.test(C)))
      || rows.find(r => r.alias && r.alias.includes(C)) || null;
  }

  // ---------- the field ----------
  const CSS = `
.ggpa-list{ position:absolute; z-index:3000; min-width:260px; max-width:min(460px, 94vw); max-height:340px; overflow:auto; padding:4px 0;
  background:var(--bg-panel, #1b222c); border:1px solid var(--bezel, #2c3644); border-radius:8px; box-shadow:0 10px 28px rgba(0,0,0,.5);
  font-family:'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; text-transform:none; letter-spacing:0; }
.ggpa-i{ display:grid; grid-template-columns:auto 1fr; gap:1px 10px; padding:6px 12px; cursor:pointer; font-size:13px; color:var(--text-primary, #e7e4dc); text-align:left; }
.ggpa-i .c{ font:600 13px 'IBM Plex Mono', monospace; color:var(--amber, #f5a623); min-width:44px; }
.ggpa-i .m{ grid-column:2; color:var(--text-muted, #8b95a5); font-size:11.5px; }
.ggpa-i.on, .ggpa-i:hover{ background:rgba(245,166,35,.12); }
.ggpa-h{ padding:6px 12px; color:var(--text-muted, #8b95a5); font-size:12px; }
.ggpa-x{ position:absolute; z-index:2; width:22px; height:22px; margin:0; padding:0; border:0; border-radius:50%; cursor:pointer;
  background:var(--text-muted, #8b95a5); color:var(--bg-panel, #1b222c); font:700 15px/22px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  text-align:center; opacity:.75; -webkit-tap-highlight-color:transparent; touch-action:manipulation; }
.ggpa-x:hover{ opacity:1; }
.ggpa-x::after{ content:''; position:absolute; inset:-9px; }   /* a bigger target for a finger */
.ggpa-x[hidden]{ display:none; }`;
  let styled = false;
  const style = () => { if (styled) return; styled = true; const s = document.createElement('style'); s.textContent = CSS; document.head.appendChild(s); };
  const esc = t => String(t == null ? '' : t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const SRCNAME = { AFAC: 'AFAC airstrip', OurAirports: '' };
  const sub = r => [r.city ? r.city + (r.st ? ', ' + r.st : '') : r.st, NA[r.country] ? (r.country === 'US' ? '' : ({ CA: 'Canada', MX: 'Mexico' })[r.country]) : r.country,
    r.priv ? 'private' : '', SRCNAME[r.src] || ''].filter(Boolean).join(' · ');
  const isIdent = v => /^[A-Za-z0-9]{3,4}$/.test(v) || (/^[A-Za-z0-9-]{5,8}$/.test(v) && /[0-9-]/.test(v));

  function attach(inp, opts){
    style();
    opts = opts || {};
    const label = opts.label || 'Airport', ES = opts.lang === 'es';
    inp.type = 'text'; inp.placeholder = opts.placeholder || label; inp.setAttribute('aria-label', label);
    inp.autocomplete = 'off'; inp.spellcheck = false; inp.setAttribute('autocapitalize', 'characters'); inp.setAttribute('autocorrect', 'off');
    inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); inp.setAttribute('aria-expanded', 'false');
    // password managers: 1Password, Bitwarden, LastPass, Dashlane ignore hints (NordPass has none; it read "ident or name" as contact info)
    inp.setAttribute('data-1p-ignore', ''); inp.setAttribute('data-bwignore', ''); inp.setAttribute('data-lpignore', 'true'); inp.setAttribute('data-form-type', 'other');
    if (!inp.title) inp.title = 'Airport: KSBA, SBA, L52, 0CA3, MMLT, an AFAC airstrip (XSQA or SQA), or the airport or city in words; pick it from the list';
    let box = null, items = [], on = -1, tok = 0, timer = 0, typed = false, was = '';
    // ---- clear (×) button ----
    const X = 22, xb = document.createElement('button');
    xb.type = 'button'; xb.className = 'ggpa-x'; xb.tabIndex = -1; xb.textContent = '×'; xb.hidden = true;
    xb.setAttribute('aria-label', ES ? 'Borrar aeropuerto' : 'Clear airport'); xb.title = ES ? 'Borrar' : 'Clear';
    inp.insertAdjacentElement('afterend', xb);
    { const pr = parseFloat(getComputedStyle(inp).paddingRight) || 0; if (pr < X + 8) inp.style.paddingRight = (X + 8) + 'px'; }
    const xPlace = () => {
      const show = !!inp.value && !inp.disabled && !inp.readOnly && inp.getClientRects().length > 0;
      xb.hidden = !show; if (!show) return;
      const r = inp.getBoundingClientRect(), b = xb.getBoundingClientRect();
      // move by the difference, so it lands right whatever the containing block is
      xb.style.left = ((parseFloat(xb.style.left) || 0) + (r.right - X - 6) - b.left) + 'px';
      xb.style.top = ((parseFloat(xb.style.top) || 0) + (r.top + (r.height - X) / 2) - b.top) + 'px';
    };
    xb.addEventListener('pointerdown', e => e.preventDefault());   // keep the field's focus (and the keyboard)
    xb.addEventListener('mousedown', e => e.preventDefault());
    xb.addEventListener('click', e => { e.preventDefault(); e.stopPropagation();
      close(); inp.value = ''; typed = true; xPlace(); inp.focus(); });
    if (window.ResizeObserver) new ResizeObserver(xPlace).observe(inp);
    ['input', 'focus', 'blur', 'change'].forEach(ev => inp.addEventListener(ev, () => setTimeout(xPlace, 0)));
    addEventListener('resize', xPlace);
    // apps also set the field's text from code (a sample-airport button, a restored plan): catch those too
    { const d = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
      try { Object.defineProperty(inp, 'value', { configurable: true, get(){ return d.get.call(this); }, set(v){ d.set.call(this, v); setTimeout(xPlace, 0); } }); } catch (e){} }
    setTimeout(xPlace, 0);
    // v1.2: page coordinates; at most once a frame and only when the place changes (iPhone: the keyboard fires a burst of viewport
    // events, and re-setting the same place each time made the page shimmer)
    let raf = 0;
    const place0 = () => { raf = 0; if (!box) return; const r = inp.getBoundingClientRect(), W = document.documentElement.clientWidth;
      const L = Math.round(scrollX + Math.max(4, Math.min(r.left, W - box.offsetWidth - 4))) + 'px', T = Math.round(scrollY + r.bottom + 3) + 'px', M = Math.round(Math.max(260, r.width)) + 'px';
      if (box.style.left !== L) box.style.left = L; if (box.style.top !== T) box.style.top = T; if (box.style.minWidth !== M) box.style.minWidth = M; };
    const place = () => { if (!raf) raf = requestAnimationFrame(place0); };
    const close = () => { tok++; clearTimeout(timer); if (box){ box.remove(); box = null; } items = []; on = -1; inp.setAttribute('aria-expanded', 'false'); };
    const hi = () => box && box.querySelectorAll('.ggpa-i').forEach((el, i) => { el.classList.toggle('on', i === on); if (i === on) el.scrollIntoView({ block: 'nearest' }); });
    function draw(rows, msg){
      if (!box){ box = document.createElement('div'); box.className = 'ggpa-list'; box.setAttribute('role', 'listbox'); document.body.appendChild(box);
        box.addEventListener('mousedown', e => { const el = e.target.closest('.ggpa-i'); if (el){ e.preventDefault(); pick(items[+el.dataset.i]); } }); }
      items = rows || [];
      box.innerHTML = msg ? `<div class="ggpa-h">${esc(msg)}</div>` : items.map((r, i) =>
        `<div class="ggpa-i" role="option" data-i="${i}"><span class="c">${esc(r.code)}</span><span class="n">${esc(r.name)}</span><span></span><span class="m">${esc(sub(r))}</span></div>`).join('');
      inp.setAttribute('aria-expanded', 'true'); on = items.length ? 0 : -1; hi(); place0();
    }
    async function run(){
      const v = inp.value.trim(), my = ++tok;
      if (v.length < 2){ if (box){ box.remove(); box = null; } items = []; on = -1; return; }
      if (!box) draw(null, ES ? 'Buscando…' : 'Searching…');
      let rows = [];
      try {
        const [mine, ours] = await Promise.all([opts.extra ? opts.extra(v).catch(() => []) : [], search(v, { filter: opts.filter, afac: opts.afac })]);
        const seen = new Set(), id = r => (r.country || '') + ':' + (r.ident || r.code); rows = [...mine, ...ours].filter(r => r.code && !seen.has(id(r)) && seen.add(id(r))).slice(0, 12);
      } catch (e){}
      if (my !== tok || document.activeElement !== inp) return;
      draw(rows, rows.length ? '' : (ES ? 'No se encontró ningún aeropuerto' : 'No airport found'));
    }
    function done(code, row){ typed = false; inp.value = code; close(); if (opts.set) opts.set(code, row || null); xPlace(); }
    function pick(r){ if (r){ done(r.code, r); inp.blur(); } }   // leave the field, so the next tap selects its text again
    function commit(){
      if (!typed) return;
      const v = inp.value.trim();
      if (!v) return done('', null);
      if (isIdent(v)) return done(v.toUpperCase(), null);
      typed = false; inp.value = was; close();   // words, nothing picked: back to the airport it had
    }
    inp.addEventListener('focus', () => { was = opts.get ? (opts.get() || '') : inp.value; setTimeout(() => { try { inp.select(); } catch (e){} }, 0); });
    inp.addEventListener('input', () => { typed = true; clearTimeout(timer); timer = setTimeout(run, 250); });
    inp.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp'){ if (!items.length) return; e.preventDefault(); on = (on + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; hi(); }
      else if (e.key === 'Enter'){ e.preventDefault(); if (box && on >= 0 && items[on]) pick(items[on]); else { close(); commit(); } inp.blur(); }
      else if (e.key === 'Escape'){ close(); }
      else if (e.key === 'Tab' && box && on >= 0 && items[on] && !isIdent(inp.value.trim())){ pick(items[on]); }
    });
    inp.addEventListener('blur', () => setTimeout(() => { close(); commit(); }, 150));
    addEventListener('scroll', place, { passive: true }); addEventListener('resize', place);
    if (window.visualViewport){ visualViewport.addEventListener('resize', place); visualViewport.addEventListener('scroll', place); }   // v1.2: the iPhone keyboard
    return { close, refresh: () => { inp.value = opts.get ? (opts.get() || '') : inp.value; xPlace(); } };
  }

  window.GGPAirport = { attach, search, lookup, afac, version: '1.3' };
})();
