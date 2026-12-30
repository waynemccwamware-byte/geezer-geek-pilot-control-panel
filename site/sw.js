// Minimal service worker — enables installability; passthrough fetch, no caching logic.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (event) => {
  const u = new URL(event.request.url);   // map tiles and the apps under this address go straight to the network
  if (u.origin !== self.location.origin || /^\/(mexican-airstrips|fly-the-approach|fly-the-route|emergency-airstrips|accident-stats|weather-history|autopilots-quiz|claude-foreflight-primer|tec-routes|fuel-to-add|atc-chair-fly|clearance-delivery|accident-tracking|flight-schedule|calibrating|outside-usa-checklist)\//.test(u.pathname)) return;
  event.respondWith(fetch(event.request).catch(() => caches.match(event.request)));
});
