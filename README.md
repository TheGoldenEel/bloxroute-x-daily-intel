# bloXroute Daily X Intel (Node.js)

This app pulls daily tweets from a fixed set of thought leaders and competitors, summarizes what happened, and generates tweet recommendations for bloXroute.

## Features

- Daily ingestion from tracked X accounts
- Summary + insights about what people discussed in the last 24 hours
- Recommended bloXroute tweets based on daily narratives
- Markdown report output and persisted data in local JSON storage

## Tracked accounts

Thought leaders:
- `@solana`
- `@eden_`
- `@HypoNyms`
- `@Austin_Federa`
- `@toly`
- `@rajgokal`
- `@MaxResnick`

Competitors:
- `@jito_sol`
- `@doublezero`
- `@Helius`
- `@rpcfast`
- `@CorvusLabsio`
- `@ERPCglobal`
- `@temporal_xyz`
- `@ShrederXyz`

## Setup

1. Install dependencies:

   `npm install`

2. Copy `.env.example` to `.env` and set credentials:

   - `X_BEARER_TOKEN`: required for X API fetches
   - `OPENAI_API_KEY`: optional (if not set, app uses fallback heuristic summary/recommendations)
   - `OPENAI_MODEL`: defaults to `gpt-4o-mini`

## Run

Run once now:

`npm run run-once`

Start daily scheduler:

`npm run schedule`

## Output

- Daily report file: `outputs/daily_report_YYYY-MM-DD.md`
- Local data store: `data/db.json`
