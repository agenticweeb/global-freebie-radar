# Router upgrade notes

How a task router (human or agent) should route freebie work to this repo,
and what to upgrade next.

## Route here when the task says

- "free tier / free credits / no-card signup / free API / free hosting /
  free domain / free course / free game" in any region or language.
- "is X still free?" — check `dead_offers` first (Mistral free tier,
  GitHub Models, Hugging Face free inference are already on record),
  then re-verify the official page before answering.
- "build a free stack for <project>" — filter `data/offers.json` by
  category + region + `card_required=false` + `kyc_required=false`,
  then verify each pick live.

## Do not route here

- Paid deals, coupons, price tracking — this dataset is free routes only.
- Anything requiring signup, card binding, KYC submission, or credentials.
  The radar labels those gates; a human passes them.

## Data contract (schema global-freebie-radar/1)

- `offers[]`: id, name, provider, category, regions[], tier, value_label,
  url, card_required, kyc_required, expires_at, claim_window_days,
  http_status, checked_at, notes.
- `dead_offers[]`: same identity fields plus status + evidence notes.
- Consumers should tolerate new categories/regions/tiers; ids are stable.

## Upgrade backlog

1. Per-offer `verified_terms_at` separate from HTTP `checked_at` — a live
   page does not prove the free terms survived.
2. Diff alerts in the 8h workflow: open an issue when a status flips to
   404/410 or a redirect leaves the official domain.
3. Region availability matrix for GLOBAL offers with country exclusions
   (e.g. Gemini free tier) instead of prose notes.
4. Value normalization (`value_usd_est`) only where the provider publishes
   a price; never invent valuations.
5. More MEA/LATAM/JP-native offers; current coverage is thinnest there.
6. Embed re-generation as a script (`scripts/embed.py`) so AGENTS.md rule 5
   stops being manual.
