// GeezerGeek Pilot shared airport service — AFAC's official Mexican aerodrome list, slim: [designator, name, municipality,
// state, lat, lon] per airstrip with a designator and a position. See ggp-airport.js. Full records stay in Mexican Airstrips.
const full = require('../lib/afac').handler;
let slim = null;   // { at, live, body } while the instance is warm; live = false: AFAC's page couldn't be read, so keep it only 15 minutes (28-Dec-2026)
exports.handler = require('../lib/cors')(async (event, ctx) => {
  if (slim && Date.now() - slim.at < (slim.live ? 6 * 3600 * 1000 : 15 * 60e3)) return out(slim);
  const r = await full({ queryStringParameters: {} }, ctx);
  if (r.statusCode !== 200) return r;
  const d = JSON.parse(r.body);
  const rows = (d.records || []).filter(x => x.des && x.lat != null && x.lon != null)
    .map(x => [String(x.des).toUpperCase().replace(/\s+/g, ''), x.name || '', x.muni || '', x.state || '', x.lat, x.lon]);
  slim = { at: Date.now(), live: !!(d.source && d.source.found), body: JSON.stringify({ source: d.source || {}, rows }) };
  return out(slim);
});
const out = ({ body, live }) => ({ statusCode: 200, body, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': live ? 'public, max-age=3600' : 'public, max-age=300', 'Netlify-CDN-Cache-Control': live ? 'public, durable, s-maxage=86400' : 'public, s-maxage=900' } });
