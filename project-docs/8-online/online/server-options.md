# Where the match server can run: options and prices
Looked up on 2026-12-24. Nothing was rented, published or signed up for.

| Option | Price | Good | Bad |
|---|---|---|---|
| **Cloudflare, free plan** (recommended) | 0 € | Game files and server in one place, encrypted address included, no computer to look after. Version is built and tested locally. | If a daily limit is reached, online play fails until 00:00 UTC. An update of the server ends running matches. |
| Cloudflare, paid plan | from $5 a month | Same version, much higher limits | Not needed for playing with friends |
| Hetzner CX23, Germany | 5.99 € a month with IPv4, plus VAT | Full control, 20 TB traffic, room for many matches | Marked "currently unavailable" on 2026-12-23. Next size CX33: 8.99 €. Somebody has to install updates. |
| Fly.io | about $7.73 a month (1 GB), plus $0.02 per GB traffic | Simple to run | Dearer than Hetzner. Frankfurt price not shown on the page, this is their example value. |
| Your PC with a Cloudflare quick tunnel | 0 € | Good for a first evening | PC must stay on, address changes every time, meant for tests only |
| Stay on claude.ai | 0 € | Already built in | Friends need a Claude account and access; own server is blocked there, so no return into a running match |

## Does the free plan suffice?
- Computing time: 13,000 GB-seconds a day are free. Our server needs about 11,000 even if it runs around the clock.
- Messages: 100,000 requests a day are free, and 20 incoming messages count as one. My estimate: about 18 hours of full 12-player matches a day.
- Game files: requests are free and unlimited, each file may have up to 25 MiB. All 377 files fit.

## Sources
- https://developers.cloudflare.com/durable-objects/platform/pricing
- https://developers.cloudflare.com/workers/platform/pricing/
- https://developers.cloudflare.com/pages/platform/limits
- https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
- https://www.hetzner.com/cloud/cost-optimized
- https://docs.fly.io/about/pricing
- https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
