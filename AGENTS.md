# AGENTS.md — Global Freebie Radar

Static site + JSON dataset. No build step, no dependencies, no tracking.

## Layout

- `index.html` — whole UI, inline CSS/JS. Embeds a copy of the data and i18n
  so `file://` works; over HTTP it fetches `data/offers.json` and
  `i18n/<lang>.json` live. After editing data or i18n, re-embed (see below).
- `data/offers.json` — source of truth. `api/offers.json` is a byte mirror.
- `i18n/{en,zh,ja,ru}.json` — UI strings, same keys in every file.
- `scripts/check_offers.py` — HTTP-checks all URLs, stamps status/date, mirrors api/.
- `scripts/make_qr.py` — QR SVG for the deployed URL (needs segno or qrcode).
- `.github/workflows/refresh.yml` — runs the checker every 8 hours.

## Hard rules

1. Official URLs only. No affiliate, referral, or shortener links.
2. Label `card_required` / `kyc_required` honestly. If unsure, mark `true`
   and say "verify" in notes. Never market a card-walled trial as free.
3. Dead or changed free routes move to `dead_offers` with evidence in notes;
   never silently delete them.
4. Run `python3 scripts/check_offers.py` before committing data changes.
   HTTP 403 = bot wall on a live official page; record it, note it.
5. Re-embed after data/i18n edits: replace the `EMBEDDED_DATA` /
   `EMBEDDED_I18N` JSON literals in `index.html` with the current files.
6. No secrets, tokens, or personal data anywhere in this repo.
7. Keep the UI dependency-free: inline CSS/JS, system fonts, works offline
   from `file://` except outbound official links.
