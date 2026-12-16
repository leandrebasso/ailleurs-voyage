// AILLEURS — coquille mise en cache, donnees toujours en reseau.
const VERSION = 'ailleurs-v3';
const SHELL = ['./', 'index.html', 'assets/app.css?v=3', 'assets/app.js?v=3',
  'assets/voyage-hero.jpg', 'assets/voyage-plage.jpg',
  'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png'];
const url = (chemin) => new URL(chemin, self.registration.scope).href;

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(SHELL.map(url))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((cles) => Promise.all(cles.filter((c) => c !== VERSION).map((c) => caches.delete(c))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const cible = new URL(e.request.url);
  if (e.request.method !== 'GET' || cible.origin !== self.location.origin) return;
  // Les pages passent toujours par le reseau d'abord : un nouveau deploiement est visible tout de suite.
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then((reponse) => {
      if (reponse && reponse.ok) { const copie = reponse.clone(); caches.open(VERSION).then((c) => c.put(e.request, copie)); }
      return reponse;
    }).catch(() => caches.match(e.request).then((cache) => cache || caches.match(url('index.html')))));
    return;
  }
  e.respondWith(caches.match(e.request).then((cache) => cache || fetch(e.request).then((reponse) => {
    if (reponse && reponse.ok) { const copie = reponse.clone(); caches.open(VERSION).then((c) => c.put(e.request, copie)); }
    return reponse;
  })));
});
