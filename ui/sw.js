const CACHE_NAME = "mj-assistant-v1";
const ASSETS = [
    "/",
    "/index.html",
    "/style.css",
    "/app.js",
    "/manifest.json"
];

self.addEventListener("install", (e) => {
    e.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
    );
});

self.addEventListener("fetch", (e) => {
    // Only cache static assets, not API calls
    if (e.request.url.includes("/api/")) {
        return fetch(e.request);
    }
    
    e.respondWith(
        caches.match(e.request).then((res) => res || fetch(e.request))
    );
});
