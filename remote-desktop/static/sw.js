// Lets phones and tablets install My Remote Desktop as an app.
// Nothing private is cached: only the app icon and an offline notice.
const CACHE = 'rd-shell-v1';
const OFFLINE = `<!DOCTYPE html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>My Remote Desktop</title><body style="margin:0;height:100vh;display:grid;place-items:center;
background:#0b0d12;color:#e8ebf2;font:16px system-ui;text-align:center;padding:24px">
<div><img src="/icon-192.png" width="64" height="64" alt=""><h2>Can't reach your computer</h2>
<p style="color:#8a93a6">Check that it's on, awake and running the app,<br>and that Tailscale is on for this device.</p>
<button onclick="location.reload()" style="padding:12px 20px;border:0;border-radius:10px;background:#5b8cff;color:#fff;font:inherit">Try again</button></div>`;

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(['/icon-192.png'])));
  self.skipWaiting();
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).catch(() => new Response(OFFLINE, { headers: { 'Content-Type': 'text/html' } })));
  } else if (new URL(req.url).pathname === '/icon-192.png') {
    e.respondWith(fetch(req).catch(() => caches.match(req)));
  }
});
