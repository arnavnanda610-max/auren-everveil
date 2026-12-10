// Network-only: never cache protected pages, tokens or manga.
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",event=>event.waitUntil(self.clients.claim()));
self.addEventListener("fetch",event=>{
 if(event.request.mode==="navigate") event.respondWith(fetch(event.request).catch(()=>new Response("<!doctype html><meta name=viewport content='width=device-width'><title>Everveil offline</title><body style='background:#09090e;color:#d5c3ff;font:18px system-ui;padding:32px'><h1>Everveil</h1><p>You are offline. Reconnect to continue reading.</p><button onclick='location.reload()'>Retry</button></body>",{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"no-store"}})));
});