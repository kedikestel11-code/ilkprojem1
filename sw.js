const CACHE_NAME = 'hesap-pwa-v1';
const STATIC_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon-180.png',
  './icon-192.png',
  './icon-512.png'
];

const ALLOWED_PATHS = new Set(
  STATIC_ASSETS.map((asset) => new URL(asset, self.location.href).pathname)
);

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin || !ALLOWED_PATHS.has(url.pathname)) {
    return;
  }

  const cacheKey = url.origin + url.pathname;

  event.respondWith(
    fetch(request)
      .then((response) => {
        if (response && response.ok && response.type === 'basic') {
          const copy = response.clone();
          caches.open(CACHE_NAME)
            .then((cache) => cache.put(cacheKey, copy))
            .catch(() => {});
        }
        return response;
      })
      .catch(() =>
        caches.match(cacheKey).then((cached) => {
          if (cached) return cached;
          if (request.mode === 'navigate') {
            return caches.match(new URL('./index.html', self.location.href).href)
              .then((fallback) => fallback || caches.match(new URL('./', self.location.href).href));
          }
          return Response.error();
        })
      )
  );
});
