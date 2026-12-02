// Minimal service worker — enough to make the app installable (PWA) and to
// serve the static shell when offline. Dynamic pages (admin, consent) are
// always fetched fresh so data is never stale; only static assets are cached.
// Bump this whenever a cached response might be stale/bad (e.g. a
// /static/vendor/... file that was once missing or broken and got cached as
// a failed/404 response forever, below) — a new name makes every client
// start from a clean cache instead of carrying the old one forward.
const CACHE = 'gps-monitor-v2';
const SHELL = [
  '/static/offline-queue.js',
  '/static/icons/icon-192.png',
  '/static/icons/icon-512.png',
  '/static/manifest.webmanifest',
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).catch(() => {}));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // Cache-first only for our own static assets; everything else goes to network.
  if (url.pathname.startsWith('/static/')) {
    event.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        // Only cache a genuinely successful response — caching a 404/500
        // would otherwise serve that failure forever, even once the real
        // file is back.
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
        }
        return res;
      }))
    );
  }
});
