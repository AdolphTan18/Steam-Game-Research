# Steam Market Research — Project Plan

## What are we actually building?

**Stated goal, in your own words:** a data science pipeline to gather and process
data from video games, analyze it, and use that analysis to support the game
you're actually coding (in Godot).

You make games in Godot, and you want data — real data, not gut feeling — to help
decide what game to build next. The idea: pull information on (almost) every game
on Steam, and use it to find **underserved niches**: genres or tags where players
clearly want something, but not many games are actually serving that want.

This plan is modeled after a YouTuber's research methodology (full catalog pull +
multiple APIs + review/owner data), adapted for a total-beginner Python setup.

## The core idea, in one sentence

Steam doesn't publish "here's what's missing from the market" — but it does expose
raw data (what exists, how popular it is, how well-reviewed it is, how it's tagged)
through several free APIs. If we collect *all* of that data and organize it well,
we can ask our own questions of it, like "which tags have high player demand but
very few games using them?"

## The pipeline — nine steps

Think of this as an assembly line. Each step takes the previous step's output and
adds something to it. We build and test each step one at a time, not all at once.

1. **Pull the full catalog** — every app ID and name on Steam (~200,000+ apps).
   This is the seed list everything else is built from. *(in progress)*
2. **Filter the catalog** — the raw list includes DLC, soundtracks, software, demos.
   We narrow it down to just games (and maybe demos), roughly ~140,000 based on the
   reference methodology.
3. **Pull per-game details** — for each surviving app: name, price, release date.
   Uses Steam's `appdetails` endpoint, one call per game, rate-limited.
4. **Pull reviews** — review count and rating per game, via Steam's `appreviews`
   endpoint.
5. **Pull SteamSpy data** — a third-party service that estimates *player counts*
   (Steam doesn't publish exact owner numbers itself, so this is the best public
   proxy).
6. **Pull tags** — genres/tags per game, reflecting both what the developer chose
   and what the community voted for. Two possible routes here (**decision point,
   see below**): scrape the live Steam store pages, or pull a tag breakdown from
   SteamSpy's API. We'll choose when we get there.
7. **Clean the data** — real-world data from free APIs is messy: missing fields,
   inconsistent formats, duplicate entries. This step makes it trustworthy.
8. **Store it in a database** — specifically SQLite, a single-file database. Once
   we have hundreds of thousands of rows with dozens of fields each, loose files
   stop being manageable — a database lets us ask precise questions
   ("show me all games tagged 'roguelike' released after 2022") instantly.
9. **Analyze it** — in a Jupyter notebook, once everything is collected. This is
   where we actually answer the original question: what's underserved?

**Analysis/dashboard tooling decision (2026-08-10):** two-stage plan, not one tool.
- **Jupyter + pandas** for exploration — grouping by tag, comparing player counts
  vs. number of games, filtering by price, etc. Code-based exploration is faster
  when you don't yet know what you're looking for, and builds directly on `pandas`.
- **Power BI** for the final dashboard — once the interesting findings are known,
  Power BI turns them into something interactive/shareable (filters, drill-downs),
  and it's an industry-recognized tool if this becomes a portfolio piece.
- **Bridge between them:** Power BI has no native SQLite connector. Once Jupyter
  produces the cleaned table(s) worth visualizing, export with `df.to_csv(...)`
  and import that CSV into Power BI. Not a blocker now, just a known small step
  for later.
- (Alternative considered, not chosen: Plotly Dash / Streamlit — stays 100%
  Python, no context switch, but more coding than Power BI's drag-and-drop.)

## Why this takes so long (and why that's expected)

Steam and SteamSpy's APIs are rate-limited — they only allow a certain number of
requests every few minutes, to stop any one person from hammering their servers.
With ~140,000 games and multiple API calls per game, the full collection process
realistically takes **hours to days running unattended** (the reference video's
version took about 150 hours — over six days). That's normal for this kind of
project, not a sign something's wrong.

Because of that, every long-running script we write needs to be:
- **Rate-limited** — deliberately paced so we don't get blocked
- **Checkpointed** — periodically saves its progress to disk
- **Resumable** — if your PC restarts or the script crashes on hour 40, it picks
  back up near where it left off instead of starting over

## Key concepts explained (for future reference)

- **venv (virtual environment)** — a private, isolated copy of Python's package
  installer for just this project, so installing something here can never break
  a different project on your machine. Analogy: a private fridge per recipe,
  instead of one shared kitchen.
- **`.env` file** — a plain text file holding secrets (like your Steam API key)
  that your script reads at startup, kept out of any code you might later share
  or upload. `.gitignore` makes sure it's never accidentally published.
- **Rate limiting** — deliberately waiting between requests so we look like a
  polite visitor to Steam's servers, not an attacker.
- **Pagination** — when an API has too much data to hand over in one response, it
  gives you a "page" plus a cursor/token to ask for the next page. We just found
  this ourselves: asking for 50,000 results only got us 50,000 back, out of a
  catalog of 200,000+ — meaning we'll need to loop, page by page, to get it all.
- **Checkpointing** — saving progress (e.g., "I've processed appids up to X") to
  a file as you go, so a crash doesn't erase hours of work.

## Where we are right now

- [x] Project folder created: `D:\Python\Steam Research`
- [x] Virtual environment set up and confirmed working
- [x] `requests` and `python-dotenv` installed
- [x] `.env` file holding the real Steam API key, kept out of any future Git repo
- [x] Confirmed the Steam Web API key works — pulled 50,000 real app entries
- [x] Handled pagination — pulled the FULL catalog: 178,276 apps, saved to
      `full_catalog.json` (~19.7 MB)
- [x] Filter to games-only — happened naturally via the `type` column (see
      SQLite milestone below), not a separate pass
- [x] Built `get_app_details.py` — pulls name/type/price/release_date per game,
      checkpoints to `game_details.jsonl`, tested resuming twice (40 unique
      appids, zero duplicates) — confirmed safe for a long unattended run
- [x] Ran the real crawl on all 178,276 games — COMPLETE. Interrupted 3 times
      (2x VS Code/sleep-related, 1x still unconfirmed cause) — checkpointing
      handled all of them with zero data loss, confirming the design worked
      exactly as intended. One side effect: a restart briefly ran two crawler
      instances at once, producing 59,198 duplicate lines and 14 corrupted
      lines in `game_details.jsonl` from write collisions — see Notes below.
- [x] **Built `load_to_sqlite.py` end to end, written by hand line-by-line**
      (schema design, nested-field extraction, placeholders, checkpointing-
      aware read). Ran successfully: **168,986 real games loaded into
      `steam_data.db`** (gap from 178,276 = rows where the original API pull
      had `"success": false`, correctly skipped).
- [ ] Everything from step 4 onward (reviews, SteamSpy, tags, cleaning up
      duplicates/junk more thoroughly)

**Note on filtering:** the catalog we pulled only excludes DLC/software/videos/
hardware at Steam's server level — it does NOT have an "include_demos" or
"include_soundtracks" flag, so those may still be mixed in. The `appdetails`
endpoint (Step 3) returns an authoritative `type` field (`game`, `demo`,
`music`, etc.) per app, so real filtering will likely happen naturally as we
pull details in Step 3, rather than as a separate pass beforehand.

## How we're working together

- Worked example first (I write and explain it) → you run and tweak it →
  independent task (you do a similar one solo)
- New syntax gets explained the first time it shows up, not assumed
- When something breaks, we diagnose *why* before changing anything — the goal
  is you understanding the reasoning, not just getting unstuck once
- Explanations should be TODDLER-simple. Small words, small steps, no assuming
  prior knowledge of anything, ever.

## Learning resources (matched to pipeline stage, read them when we get there)

- **Stage 1 — HTTP requests & APIs — DONE (quizzed, passed):**
  - [Real Python: Python's Requests Library (Guide)](https://realpython.com/python-requests/)
  - [Real Python: Python & APIs — A Winning Combo for Reading Public Data](https://realpython.com/python-api/)
- **Stage 2 — Data cleaning:** [pandas official docs](https://pandas.pydata.org/docs/)
- **Stage 3 — SQLite storage:**
  - [freeCodeCamp: How to Work with SQLite in Python](https://www.freecodecamp.org/news/work-with-sqlite-in-python-handbook/)
  - [Dataquest: Working with SQLite Databases using Python and Pandas](https://www.dataquest.io/blog/python-pandas-databases/)
- **Stage 4 — Web scraping (only if we scrape tags instead of using SteamSpy):**
  - [Real Python: Beautiful Soup — Build a Web Scraper With Python](https://realpython.com/beautiful-soup-web-scraper-python/)

## Reference — file open() modes

The second argument to `open(filename, MODE, encoding="utf-8")`. Get this
wrong and you can silently lose data (e.g. `"w"` on a file you meant to only
read from wipes it), so always pick deliberately, don't default on autopilot.

| Mode | Name | What it does | Used where in this project |
|---|---|---|---|
| `"r"` | Read | Opens an existing file to read from. Does NOT create or modify it. Errors if the file doesn't exist. | `load_rows()` in `load_to_sqlite.py`, reading `game_details.jsonl` |
| `"w"` | Write | Creates the file if missing, or **wipes it completely** and starts fresh if it already exists. | `get_full_catalog.py`, saving `full_catalog.json` (only written once, at the end) |
| `"a"` | Append | Creates the file if missing, otherwise adds new content to the END without touching what's already there. | `get_app_details.py`, writing each new line to `game_details.jsonl` — this is what makes checkpointing possible |
| `"x"` | Exclusive create | Creates a new file, but **errors out** if it already exists (won't silently overwrite). Not used yet in this project, but useful when you specifically want to prevent accidentally clobbering an existing file. | — |

## Pending quiz — pick back up here

**Quiz 1 — SQLite Reviewer (question 1 answered correctly, 2-6 still open):**
2. Why do you have to define the table's columns before inserting any rows,
   instead of just figuring it out as you go?
3. `price_overview` is a nested dictionary inside each jsonl row. Why can't
   you just dump that whole dictionary into one column?
4. What's the actual danger of writing
   `f"INSERT INTO games VALUES ({name})"` instead of using `?` placeholders?
5. What does marking `appid` as `PRIMARY KEY` protect you from?
6. What does `conn.commit()` actually do, and what would happen if you
   forgot to call it?

**Quiz 2 — API Script Reviewer (not started):**
1. What's the real difference between a pagination loop and a per-item loop?
   Name which one each of our two existing scripts uses.
2. `get_full_catalog.py` doesn't checkpoint. `get_app_details.py` does.
   What's the actual reasoning that decides which scripts need it?
3. A script's estimated runtime is 4 days and it has NO checkpointing. What
   specifically goes wrong if it crashes on day 3?
4. Why is each request inside `get_app_details.py`'s loop wrapped in
   `try/except`, instead of letting any error just crash the script?
5. Steam allows ~200 requests per 5 minutes. Walk through the math: how do
   you turn that into a `time.sleep(...)` value?

## Notes / gotchas we ran into (keep adding to this)

- **Restarting a "stopped" script without confirming the old process is truly
  dead can run two copies at once.** Two processes appending to the same file
  simultaneously (no coordination between them) can literally splice their
  text together mid-write, producing corrupted, unparseable lines — we found
  14 of these in `game_details.jsonl`, all missing their own beginning. Lesson:
  before restarting a crawl you *think* stopped, check with `tasklist` (or
  Task Manager) that no `python.exe` is still running, not just that the
  terminal looked idle. Also always write file-reading code (`load_rows()`,
  `load_already_done()`) to skip-and-count unparseable lines rather than
  crash on them — cheap insurance against exactly this scenario.
- **VS Code has two separate "Run" systems that don't talk to each other.**
  The Python extension's "Select Interpreter" only controls its own official
  Run button. The "Code Runner" extension (the one giving `[Running] ...`
  output) has its *own* separate setting for which Python to use, and ignores
  the interpreter you picked unless you tell Code Runner directly. We fixed
  this by adding `code-runner.executorMap` to `.vscode/settings.json`,
  pointing it at the venv's `python.exe` explicitly.
- **`.vscode/settings.json` only works if the *folder* is opened in VS Code**,
  not just a single loose file. File → Open Folder → the project folder.
- **PowerShell blocks running local scripts by default** (a security default,
  not a bug). `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`
  loosens that just for the current terminal window (resets when you close it)
  so `venv\Scripts\Activate.ps1` is allowed to run.
- **Relative paths depend on where your terminal currently "is."**
  `.\venv\Scripts\Activate.ps1` only works if your terminal's current folder
  is already the project folder (`cd` there first). Otherwise use the full
  path, or `cd "D:\Python\Steam Research"` first.
- **An API returning 200 (success) does NOT guarantee the body is JSON.**
  Always check `response.headers.get("content-type")` (or wrap `.json()` in
  a try/except) before trusting `.json()` to work.
- **Steam's `GetAppList` endpoint caps results per request** — asking for
  50,000 got exactly 50,000 back, not the full 200,000+ catalog. This means
  the API paginates: it likely hands back a cursor (something like
  `last_appid` / `have_more_results`) to fetch the next chunk. Confirming
  this next.
