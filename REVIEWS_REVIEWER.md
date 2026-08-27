# Reviews Reviewer — read this, then build `get_reviews.py` yourself

You already answered this design on paper via the "Practice" section at the
bottom of `API_SCRIPT_REVIEWER.md`. This doc turns that design into a build
plan, and points out the one genuinely new idea. Everything else is a pattern
you've already written once in `get_app_details.py` — recognizing that and
reusing it is the actual skill here, not memorizing new syntax.

## The data we're after

Endpoint: `https://store.steampowered.com/appreviews/{appid}`

Query params to send:
- `json=1`
- `num_per_page=0` — we don't want individual review text, just the totals.
  Setting this to 0 keeps each response small and fast.
- `filter=all`, `language=all`, `purchase_type=all` — cast the widest net.

The response has a `query_summary` dict inside it with the fields we actually
want: `review_score`, `review_score_desc`, `total_positive`, `total_negative`,
`total_reviews`.

## The one new idea: where do the appids come from?

`get_app_details.py` looped over `full_catalog.json` — the raw, unfiltered
178,276-entry list. For reviews, looping over that same raw list would waste
requests on DLC, demos, and software that we already know (from `steam_data.db`)
aren't real games.

Instead: read appids **out of `steam_data.db`**, filtered to `type = 'game'`.
This is the same `sqlite3` toolkit from `load_to_sqlite.py`, just used to
*read* instead of *write*:

```python
import sqlite3
conn = sqlite3.connect("steam_data.db")
cursor = conn.execute("SELECT appid FROM games WHERE type = 'game'")
appids = [row[0] for row in cursor.fetchall()]
conn.close()
```

**Question to think about:** `cursor.fetchall()` returns a list of tuples,
like `[(10,), (20,), (30,)]` — one-element tuples, one per row, because the
query only selected one column. Why does `[row[0] for row in ...]` fix that
into a plain list of numbers? What would happen if you just used `appids =
cursor.fetchall()` directly and tried to use it later?

## Everything else is a pattern you've already built

Go re-read `get_app_details.py` with these specific questions in mind — don't
copy it, but notice the shape:

1. **`load_already_done()`** — how did it read a `.jsonl` checkpoint file and
   build a set of appids already handled? You need the exact same function
   for `game_reviews.jsonl`.
2. **The fetch function** (`fetch_details` there) — how did it check
   `status_code`, then try/except around `.json()`, then check for a
   "did this actually work" flag before trusting the data? Your
   `fetch_reviews(appid)` needs the same three checks, just against the
   `appreviews` response shape instead of `appdetails`'s.
3. **The main loop** — how did it combine: skip-if-already-done, respect
   `TEST_LIMIT`, wrap the fetch in try/except, write + `.flush()` immediately,
   print progress every 50, `time.sleep(...)` between requests? All of that
   transfers directly.

## Rate limit note (be honest with yourself here)

Steam doesn't publish an official number for the `appreviews` endpoint the
way the store API loosely implies ~200 requests/5min. Pick a `SLEEP_SECONDS`
that's at least as polite as what `get_app_details.py` used (2.0s), and adjust
based on what you observe (any 429 or error responses = back off).

## Build it

Rough skeleton — same style as the one that got you `load_to_sqlite.py`:

```python
# import json, os, sqlite3, time, requests
# DB_FILE = "steam_data.db"
# CHECKPOINT_FILE = "game_reviews.jsonl"
# TEST_LIMIT = ...
# SLEEP_SECONDS = ...

# def load_game_appids(): ...      <- the new idea above
# def load_already_done(): ...     <- copy the pattern, don't copy-paste the code blind
# def fetch_reviews(appid): ...    <- same 3 checks, new URL + new fields
# def main():
#     load appids, load already_done, compute remaining/estimate
#     loop, skip done, respect TEST_LIMIT, try/except fetch, write+flush, sleep
```

Paste what you write — even partial, even if you're stuck on one function —
and we'll go through it together, same as last time.
