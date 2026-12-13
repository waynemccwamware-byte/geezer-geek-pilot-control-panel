// GeezerGeek Pilot shared airport service (13-Dec-2026): wraps a function handler so every GeezerGeek Pilot app (other
// Netlify sites) can call it from the browser. Read-only public data, so any origin may read it.
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' };
module.exports = handler => async (event, ctx) => {
  if (event && event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: CORS, body: '' };
  const r = await handler(event, ctx);
  return Object.assign({}, r, { headers: Object.assign({}, r.headers || {}, CORS) });
};
