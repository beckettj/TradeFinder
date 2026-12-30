# TradeFinder

A fantasy football trade recommender. It imports a user's Sleeper league, projects player points, and suggests trades that improve the user's lineup, with a plain-language reason for each.

This is also a learning project. The owner is a beginner using it to gain experience with unfamiliar tools, so understanding the code matters as much as finishing it.

## Current status

Milestone 1 is done. Working on: milestone 2 (not started).

- **Exists:** Postgres in Docker (`compose.yaml`), tables (`backend/app/tables.py`) with Alembic migrations, the loader (`backend/ingest/nflverse.py`), tests, and a daily systemd timer (`ops/`).
- **Data:** `weekly_stats` and `injuries` cover QB, RB, WR, TE, and K from 2016 on. `players` has every position. `sleeper_players` links Sleeper IDs to ours; a few current players have no link.
- **Next:** the rolling-average baseline model and backtesting.
- Tests that need Postgres use the `test_engine` fixture, which connects to a separate `tradefinder_test` database.

The rest of the stack and layout below is planned, not built. Check what exists before relying on it, and update this section as things land.

## How to work with me

**Learning by doing comes before speed.** I want to write code and use the tools myself, understand how they work, and be able to discuss them in interviews. Don't build whole features for me while I watch.

For each step:

1. **Explain first.** Say what we're doing, why, and where it fits in the project. Define new terms and tools in a sentence. Before running a command or using a skill, say what it does.
2. **Give me a part to do.** Choose the piece that teaches the most, such as a query, a core function, a test, or a tool's main commands. Give me the goal, the file, any syntax I need, and how to check it. Then stop and wait for me.
3. **Take the repetitive parts yourself.** Handle boilerplate and config, but explain the lines that matter.
4. **Help without taking over.** If I'm stuck, start with a hint, then a bigger hint. Give the full answer if I ask for it. Review what I write and explain any problems before fixing them.
5. **Tell me what to review**, in two groups:
   - **Decide:** choices that need my input, with the options, tradeoffs, and your recommendation.
   - **Understand:** specific files or lines worth reading, and what to notice in them.
6. **Finish with a check.** Show how to see it working, then ask me one interview-style question about it and give feedback on my answer.

Also:

- Work in small pieces that can be run and checked one at a time.
- When there's a real design choice, name the main alternative and why you didn't pick it.
- Prefer simple, readable code over clever code. Comments explain why, not what.
- When something breaks, explain how to find the cause, not just the fix.
- Finish the current milestone before starting the next. Don't add tools outside the stack without asking.
- If I say "just do it", skip the teaching for that task only.

## Stack

| Tool | Job in this project |
| --- | --- |
| Python + FastAPI | Backend: serves projections and trades to the frontend as JSON |
| Postgres | Stores players, weekly stats, leagues, projections, and model results |
| Next.js | Frontend: the web pages users see |
| nflverse | Source of historical NFL stats |
| Sleeper API | Source of leagues, rosters, and scoring settings |
| LightGBM | Gradient boosting projection model |
| PyTorch | Sequence model and player embeddings (milestone 6) |
| PuLP | Finds the highest-scoring legal lineup |

## Planned layout

```
backend/
  app/         FastAPI routes and database access
  ingest/      nflverse and Sleeper loaders
  models/      projection models and backtesting
  optimizer/   lineup optimizer and trade search
  tests/
frontend/      Next.js app
ops/           systemd files for the daily job
```

## Milestones

Check one off only when it runs and has been verified.

- [x] 1. Ingest nflverse data into Postgres with a scheduled job.
- [ ] 2. Baseline projection model (rolling average), then gradient boosting, with backtested MAE logged in `model_runs`.
- [ ] 3. Sleeper league import plus the lineup optimizer.
- [ ] 4. Trade search plus reasoning text.
- [ ] 5. Trend signals.
- [ ] 6. PyTorch sequence model and player embeddings, benchmarked against gradient boosting.
- [ ] 7. Auth, deployment, accuracy page, and README.

## Rules that prevent subtle bugs

### Data
- Ingestion must be safe to re-run: use upserts (insert, or update if the row exists), so a repeated job never creates duplicates.
- nflverse and Sleeper use different player IDs. Join through an ID mapping table, never on player names.
- Store raw stats and compute fantasy points from scoring settings. Leagues score differently, so one stored points total would be wrong for many of them.
- Sleeper's full player list is large. Cache it and fetch it at most once a day.

### Models
- No data leakage: a prediction for week N may only use information available before week N. This includes rolling averages, which must exclude the week being predicted.
- Split train and test data by time, never randomly.
- Compare every model on the same players, weeks, and scoring settings. A new model must beat the rolling average to be worth keeping.
- Log every backtest to `model_runs`, including disappointing ones, with the model, parameters, test period, and MAE (mean absolute error: the average miss, in fantasy points).

### Optimizer and trades
- Read roster slots and scoring from the imported league; don't hardcode them.
- Value a trade by how much it changes the best possible lineup, not by summing player projections. Points on the bench don't count.
- Check the trade from the other team's side too. A trade they would never accept isn't a useful suggestion.
- Reasoning text must come from the numbers that produced the recommendation, never invented justification.

### Secrets
- Keep passwords and keys in `.env`, which must be in `.gitignore` before it is created. Commit a `.env.example` with placeholder values.

## Commands

Run from the project root. Add new commands only after they have been run successfully.

```bash
cp .env.example .env            # first-time setup only: then set a real password
docker compose up -d --wait     # start Postgres
docker compose exec db psql -U tradefinder -d tradefinder    # open a SQL prompt
docker compose down             # stop Postgres, keep the data
```

Never add `-v` to `docker compose down`: it deletes the database's data.

Run these from `backend/`:

```bash
uv run alembic revision --autogenerate -m "describe the change"    # write a migration after editing tables.py
uv run alembic upgrade head     # apply migrations to Postgres
uv run alembic current          # show which migration the database is on
uv run python -m ingest.nflverse    # load the current season (safe to re-run)
uv run python -m ingest.nflverse --all    # reload every season since 2016
uv run pytest                   # run the tests (Postgres must be running)
```

The daily job (these work from any folder):

```bash
systemctl --user start tradefinder-ingest.service       # run the loader now
journalctl --user -u tradefinder-ingest -n 20           # read its log
systemctl --user list-timers tradefinder-ingest.timer   # show the next run
systemctl --user daemon-reload  # after editing a file in ops/
```

Read every migration before applying it. Autogenerate misses some changes, including primary key changes.

## Keeping this file useful

Update the status, layout, milestones, and commands when they change. Keep it short: it is loaded into every session.
