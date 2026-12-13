// GeezerGeek Pilot shared airport service — pass-through to the FAA's ADDS US_Airport and Runways layers, used by
// ggp-airport.js only if a browser refuses the FAA's server directly (CORS). Copied from Fly the Route's adds.js.
const BASE = 'https://services6.arcgis.com/ssFJjBXIUyZDrSYZ/arcgis/rest/services/';
const OK = new Set(['US_Airport', 'Runways']);
exports.handler = require('../lib/cors')(async (event) => {
  const q = Object.assign({}, (event && event.queryStringParameters) || {});
  const svc = q.svc; delete q.svc;
  if (!OK.has(svc)) return { statusCode: 400, headers: { 'Content-Type': 'text/plain; charset=utf-8' }, body: 'Unknown service' };
  try {
    const res = await fetch(BASE + svc + '/FeatureServer/0/query?' + new URLSearchParams(q).toString());
    return { statusCode: res.status, body: await res.text(), headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': res.ok ? 'public, max-age=21600' : 'no-store' } };
  } catch (e) { return { statusCode: 502, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }, body: 'ADDS unavailable: ' + e.message }; }
});
