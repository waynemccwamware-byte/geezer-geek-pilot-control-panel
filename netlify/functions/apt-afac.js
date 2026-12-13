// GeezerGeek Pilot shared airport service — AFAC's official Mexican aerodrome list, slim: [designator, name, municipality,
// state, lat, lon] per airstrip with a designator and a position. See ggp-airport.js. Full records stay in Mexican Airstrips.
const full = require('../lib/afac').handler;
let slim = null;   // { at, body } while the instance is warm
exports.handler = require('../lib/cors')(async (event, ctx) => {
  if (slim && Date.now() - slim.at < 6 * 3600 * 1000) return out(slim.body);
  const r = await full({ queryStringParameters: {} }, ctx);
  if (r.statusCode !== 200) return r;
  const d = JSON.parse(r.body);
  const rows = (d.records || []).filter(x => x.des && x.lat != null && x.lon != null)
    .map(x => [String(x.des).toUpperCase().replace(/\s+/g, ''), x.name || '', x.muni || '', x.state || '', x.lat, x.lon]);
  slim = { at: Date.now(), body: JSON.stringify({ source: d.source || {}, rows }) };
  return out(slim.body);
});
const out = body => ({ statusCode: 200, body, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=3600', 'Netlify-CDN-Cache-Control': 'public, durable, s-maxage=86400' } });
