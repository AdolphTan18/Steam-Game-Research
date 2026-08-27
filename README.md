# Steam Game Research

A data pipeline that pulls (almost) every game on Steam — catalog, pricing,
reviews, tags, and third-party owner estimates — to find **underserved
niches**: genres or tags where players clearly want something, but not many
games are actually serving that want. Built to inform real decisions about
what to build next as an indie developer, not just for the data itself.

## The core idea

Steam doesn't publish "here's what's missing from the market" — but it does
expose raw data (what exists, how popular it is, how well-reviewed it is,
how it's tagged) through several free APIs. Pull enough of it and organize
it well, and you can ask your own questions of it: *which tags have high
player demand but very few games using them?*

Concretely, the pipeline builds toward one comparison per tag:

| Signal | What it measures | Source |
|---|---|---|
| Supply | How many games already claim this tag | Store tags |
| Demand (volume) | How many people own/play games with this tag | SteamSpy |
| Demand (engagement) | How many people cared enough to leave a review | Steam reviews |
| Demand quality | Are existing entries actually satisfying players? | Review score |
| Confound control | Price, release date, free-vs-paid | Store details |

A tag with high demand and thin supply is a candidate underserved niche.

## Pipeline status

1. ✅ Pull the full catalog — every app ID on Steam (`get_full_catalog.py`)
2. ✅ Filter to games — happens naturally via the `type` field, not a
   separate pass
3. ✅ Pull per-game details — name, price, release date (`get_app_details.py`)
4. ⏳ Pull reviews — review count + score per game (design doc:
   `REVIEWS_REVIEWER.md`, script not yet built)
5. ⏳ Pull SteamSpy owner estimates
6. ⏳ Pull tags (open decision: scrape store pages vs. SteamSpy's tag
   breakdown)
7. ⏳ Clean the data
8. ✅ Store it in SQLite (`load_to_sqlite.py`)
9. ⏳ Analyze in Jupyter/pandas, then a Power BI dashboard

See `PIPELINE_OVERVIEW.md` for the full reasoning behind every stage, and
`PROJECT_PLAN.md` for the detailed build log.

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in a real
[Steam Web API key](https://steamcommunity.com/dev/apikey):

```
STEAM_API_KEY=your_key_here
```

## Running the pipeline

Each script is rate-limited and checkpointed — safe to interrupt and resume,
since a full crawl can take hours to days.

```bash
python get_full_catalog.py      # → full_catalog.json
python get_app_details.py       # → game_details.jsonl (resumable)
python load_to_sqlite.py        # → steam_data.db
```

## Design docs

This project was built as a learning exercise, and the reasoning behind each
script's design is written down, not just the code:

- `API_SCRIPT_REVIEWER.md` — the 5-question framework used to design every
  API-pulling script (loop shape, rate limits, checkpointing, error handling)
- `SQLITE_REVIEWER.md` — how the SQLite loader was designed
- `REVIEWS_REVIEWER.md` — design guide for the (in-progress) reviews script
- `PYTHON_SYNTAX_SHEET.md` — syntax reference built up along the way
- `quiz.html` — a self-contained, self-gradable knowledge check covering
  the project end to end (open it directly in a browser)

## Tooling

- **Collection:** Python, `requests`, Steam Web API + store API, SteamSpy
  (planned)
- **Storage:** SQLite
- **Analysis (planned):** Jupyter + pandas for exploration, Power BI for the
  final dashboard
