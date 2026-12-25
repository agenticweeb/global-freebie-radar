# Global Freebie Radar

**Live site: https://global-freebie-radar.pages.dev/**

Real free tiers, credits and free content worldwide — official links only,
card/KYC traps labeled, dead offers kept on record.

50 offers across AI & APIs, Cloud & Servers, Dev Tools, SaaS & Productivity, Domains & Email, Courses & Certs, Games & Media, Design & Video, Education / Student, Creator Perks, covering GLOBAL, US, EU, CN, JP,
RU_CIS, MEA and LATAM. UI in English, 中文, 日本語 and Русский.

## Use it

Open `index.html` in a browser — it works from `file://` with embedded data.
For live JSON, serve the folder:

```sh
python3 -m http.server 8000
# http://localhost:8000/
```

Features: search, sticky filters (category / region / tier / no-card /
no-KYC / expiring / saved), sort, grid ⇄ table, light/dark theme,
save + claimed tracking in `localStorage`, per-offer "copy agent prompt",
shortlist prompt export, and a Dead & changed tab.

## Data

- `data/offers.json` — source of truth (schema `global-freebie-radar/1`)
- `api/offers.json` — byte-identical mirror for API-style consumers
- `llms.txt` — agent-readable summary and usage rules

Every URL was HTTP-checked on the `checked_at` date in the data. HTTP 403
means the official site bot-walled the automated check (Epic, Canva,
Paystack, Ko-fi at last check) — the URL is official and live in a browser.
Verify terms on the official page before signing up; free tiers change
without notice.

## Refresh

```sh
python3 scripts/check_offers.py   # re-checks all URLs, mirrors api/
```

`.github/workflows/refresh.yml` runs this every 8 hours on GitHub and
commits refreshed statuses.

## QR code

```sh
pip install segno
python3 scripts/make_qr.py https://your-host.example/ qr.svg
```

## Contribute an offer

Official URL only, honest `card_required` / `kyc_required` flags, region
limits in notes. Dead free routes go to `dead_offers` with evidence — see
`AGENTS.md`. Router integration notes: `docs/ROUTER_UPGRADE_NOTES.md`.

## License

MITNC-1.1 — see `LICENSE`. Source-available, not OSI open source.
