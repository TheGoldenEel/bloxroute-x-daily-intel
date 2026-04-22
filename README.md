# bloXroute Daily X Intel

This app pulls daily tweets from a fixed set of thought leaders and competitors, summarizes what happened, and generates tweet recommendations for bloXroute.

## Features

- Daily ingestion from tracked X accounts
- Summary + insights about what people discussed in the last 24 hours
- Recommended bloXroute tweets based on daily narratives
- Markdown report output and persisted data in SQL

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

1. Create a virtual environment and install dependencies:

   `pip install -r requirements.txt`

2. Copy `.env.example` to `.env` and set credentials:

   - `X_BEARER_TOKEN`: required for X API fetches
   - `OPENAI_API_KEY`: optional (if not set, app uses fallback heuristic summary/recommendations)
   - `OPENAI_MODEL`: defaults to `gpt-4o-mini`

## Run

Run once now:

`python main.py --mode run-once`

Start daily scheduler:

`python main.py --mode schedule`

## Output

- Daily report file: `outputs/daily_report_YYYY-MM-DD.md`
- Database: configured by `DATABASE_URL` (defaults to sqlite file `bloxroute_x_intel.db`)
