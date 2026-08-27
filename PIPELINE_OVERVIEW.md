# Steam Research Pipeline — Reference Document

Read this whenever you've lost the thread. It won't teach you syntax — that's
what the `*_REVIEWER.md` docs are for. This answers a different question:
**why does this pipeline have this shape, and what is each stage actually
buying us?**

---

## 1. The research question, stated precisely

You're not "collecting Steam data." You're trying to estimate, per tag/genre,
a **demand-to-supply ratio**:

> For a given tag (e.g. "roguelike," "cozy farming," "immersive sim"), how
> many players clearly want games like this (demand signal), versus how many
> games currently exist to serve that want (supply count)?

A tag with high demand and low supply is a candidate underserved niche — a
reason to consider building there. A tag with high supply and mediocre demand
is a crowded, low-opportunity space. **Every stage in this pipeline exists to
produce one column of that eventual calculation.** If you ever forget why a
stage matters, ask: "which side of demand/supply does this feed?"

| Signal | What it measures | Which stage produces it |
|---|---|---|
| Supply | How many games already claim this tag | Stage 6 (tags) |
| Demand (volume) | How many people own/play games with this tag | Stage 5 (SteamSpy owners) |
| Demand (engagement proxy) | How many people cared enough to leave a review | Stage 4 (reviews) |
| Demand quality | Are existing entries in this tag actually satisfying players, or is the niche full of games people bounce off? | Stage 4 (review score) |
| Confound control | Price, release date, free-vs-paid — so you don't mistake "cheap/free game got lots of owners" for "this tag is in demand" | Stage 3 (details) |

Steam will never hand you "underserved niches" directly — no API returns
that. You're reconstructing it yourself from primary-source counts. That's
the entire premise of the project.

---

## 2. The pipeline, stage by stage

Each stage takes the previous stage's output file/table as input and adds
exactly one thing. This is deliberate — a stage that tries to do two things
at once is harder to test, harder to resume, and harder to debug when it's
running unattended for days.

### Stage 1 — Full catalog ✅ DONE
- **What:** every app ID + name Steam has, via `IStoreService/GetAppList/v1`.
- **Why it has to come first:** it's the seed list. Every later stage is
  "for each appid in this list, go get one more fact about it." Without a
  master list, there's nothing to loop over.
- **Why it needed a pagination loop, not one call:** the API caps each
  response at 50,000 results; the real catalog is ~178k. One request
  physically cannot hold the answer — you have to chase pages via
  `last_appid` / `have_more_results` until the server says stop.
- **Output:** `full_catalog.json`, 178,276 apps.
- **Script:** `get_full_catalog.py`

### Stage 2 — Filter to games-only ✅ DONE (folded into Stage 1 + 3)
- **What:** exclude DLC, soundtracks, software, videos, hardware.
- **Why it matters:** if you compute demand/supply ratios over a tag that
  includes soundtrack DLC entries, your supply counts are inflated with
  noise that was never a "game" competing for the same players.
- **Reality check (verified today):** `get_full_catalog.py` already passes
  `include_dlc=False`, `include_software=False`, `include_videos=False`,
  `include_hardware=False` to the API itself. Result: of the 168,986 rows
  that made it into `steam_data.db`, **168,985 are `type='game'`, 1 is
  `advertising`.** There was never a meaningful separate filtering pass
  needed — it happened almost entirely upstream, for free. (Demos/music
  weren't explicitly excluded by those flags, but in practice they're not
  showing up in meaningful numbers either.)

### Stage 3 — Per-game details ✅ DONE
- **What:** name, type, price, free/paid, release date — via
  `store.../api/appdetails`, one call per appid.
- **Why it's needed before reviews/SteamSpy:** it's the confound-control
  layer. "This tag has huge owner counts" is a different finding if every
  game in that tag is free-to-play versus $60 premium. You need these
  covariates on hand before you can interpret demand numbers honestly.
- **Why per-item loop, not pagination:** `appdetails` only ever answers for
  ONE appid per call — there's no "give me 50,000 games' details in one
  response" option. 178,276 separate questions, not pages of one big answer.
- **Why checkpointed:** 178,276 calls × ~2s delay ≈ 99 hours. A multi-day
  unattended job WILL get interrupted (it was — 3 times) — checkpointing to
  `.jsonl` line-by-line is what let it survive that with zero data loss.
- **Output:** `game_details.jsonl` (has known duplicate/corruption issue —
  see §4).
- **Script:** `get_app_details.py`

### Stage 4 — Reviews ⏳ IN PROGRESS (you're building this now)
- **What:** review count + review score per game, via
  `store.../appreviews/{appid}`, `num_per_page=0` to skip pulling actual
  review text and just get the aggregate summary.
- **Why it matters:** review *volume* is your best engagement-based demand
  proxy until Stage 5 gives you owner counts. Review *score* is the quality
  filter — it separates "this tag is in demand and well-served" from "this
  tag is in demand but every existing entry disappoints people," which is
  actually the more interesting kind of underserved niche.
- **Why the appid source changed:** loop over `steam_data.db` filtered to
  `type='game'` rather than the raw catalog — no point spending a request
  asking for review data on a soundtrack or the one stray `advertising` row.
- **Guide:** `REVIEWS_REVIEWER.md` (no finished script yet — that's your
  build).

### Stage 5 — SteamSpy owner estimates ⏳ NOT STARTED
- **What:** SteamSpy's estimated owner-count ranges per game (a third-party
  service; Steam itself never publishes real owner numbers).
- **Why it matters:** this is the actual demand-volume number the whole
  premise depends on. Review count is a proxy *for* this — SteamSpy is
  closer to the real thing.
- **Design question you'll answer when you get here:** SteamSpy's API has
  its own rate limits, separate from Steam's — expect another 5-question
  design pass before writing this one, same framework as before.

### Stage 6 — Tags ⏳ NOT STARTED, has an open decision
- **What:** genre/community tags per game — the supply-side dimension
  everything else gets grouped by.
- **Open decision:** scrape live Steam store pages (more complete, more
  fragile, needs `BeautifulSoup`) vs. pull SteamSpy's tag breakdown (easier,
  possibly less complete). Not decided yet — worth revisiting once Stage 5
  is built, since you'll already be deep in SteamSpy's API by then and can
  judge its tag data quality firsthand.

### Stage 7 — Clean ⏳ NOT STARTED
- **What:** resolve missing fields, inconsistent formats, and — critically —
  the duplicate/corrupted lines already known to exist in `game_details.jsonl`
  (see §4) before they propagate into joined analysis tables.
- **Why it's its own stage and not baked into loading:** cleaning decisions
  (how to handle a missing price? a duplicate appid with conflicting values?)
  are judgment calls that deserve to be visible and deliberate, not buried
  inside a loader script where they're easy to get wrong silently.

### Stage 8 — Store in SQLite ✅ DONE (details only so far)
- **What:** `steam_data.db`, currently just the `games` table (168,986 rows).
- **Why a database instead of just keeping JSON/JSONL files around:** once
  you're joining games × reviews × tags × SteamSpy data and asking grouped
  questions ("average review score for games tagged 'roguelike' released
  after 2022"), you want indexed, queryable, relational storage — not
  re-parsing multi-GB JSON files into memory every time you ask a question.
  This is also where reviews/SteamSpy/tags will eventually become their own
  tables, joined on `appid`.
- **Why `?` placeholders, not f-strings, in the INSERT:** not just style —
  gluing a game's actual name into raw SQL text is a real SQL-injection
  vector the moment any title contains a quote character, and it breaks on
  perfectly normal input, not just adversarial input.

### Stage 9 — Analyze ⏳ NOT STARTED (the actual payoff)
- **What:** Jupyter + pandas to compute the demand/supply ratio from §1 per
  tag, find the outliers, then Power BI for a shareable dashboard once the
  interesting findings are known (CSV export is the bridge — Power BI has no
  native SQLite connector).
- **Why this comes dead last:** every prior stage is instrumentation. This
  is where the actual research question from §1 gets answered. Everything
  before this is "get honest numbers into one place you can query."

---

## 3. Engineering principles that repeat at every stage

These aren't Steam-specific tricks — they're standard practice any time
you're pulling data from a real-world API at scale, and you'll rebuild these
same instincts on the next project too.

- **Rate limiting** — deliberate `time.sleep()` between requests. Not
  optional politeness — hammering a free public API gets your IP blocked,
  which ends the whole run.
- **Checkpointing** — persist progress to disk as you go (`.jsonl`, one line
  per result, `.flush()`'d immediately), not just at the end. The decision
  rule: if a script's estimated runtime is longer than you'd be willing to
  lose and restart from zero, it needs this. A 1-minute script doesn't; a
  4-day script absolutely does.
- **Resumability** — on startup, read what's already checkpointed and skip
  it. This is what makes a crash on hour 40 cost you nothing instead of
  costing you 40 hours.
- **Idempotent inserts** (`INSERT OR REPLACE`, `PRIMARY KEY` constraints) —
  running a load script twice shouldn't produce duplicate or corrupted rows.
  Notably, this discipline existed at the SQLite layer but NOT at the
  file-append layer — which is exactly how the duplicate-line issue in §4
  happened. Lesson for every future stage: idempotency has to be enforced at
  every layer data passes through, not just the last one.
- **Defensive parsing** — never trust `.json()` to succeed just because
  `status_code == 200`; never let one bad row (missing field, malformed
  JSON) crash a loop that's 90% through a multi-day run. Log it as a failure
  and move on.

---

## 4. Known technical debt (don't forget these exist)

- **`game_details.jsonl` has 59,198 duplicate lines and 14 corrupted lines.**
  Cause: a restart of the crawler happened while an old instance was still
  alive, so two processes appended to the same file concurrently with no
  coordination — occasionally splicing two writes together mid-line. Not yet
  cleaned up. This needs to be resolved in Stage 7, and it's the reason
  `load_to_sqlite.py`'s `load_rows()` skips-and-counts unparseable lines
  instead of crashing on them.
- **The stray `advertising`-type row** in `steam_data.db` — harmless at n=1,
  but worth remembering it's there if a query ever returns a suspicious
  extra row.

---

## 5. How we're actually working (so this doesn't get re-litigated)

For every new pipeline stage: you get a `*_REVIEWER.md` — concepts, the one
or two genuinely new ideas, pointers back to patterns you've already built,
and a comment-only skeleton. **You write the actual script.** Paste your
attempt (even partial, even broken) and it gets reviewed with you, not
rewritten for you. The one exception: fixing a bug in code you already wrote
is maintenance, not a new learning step, and doesn't need to go through this
process.

You're being treated as a 3rd-year data science student here, not a total
beginner: expect concepts explained once with real reasoning, not
step-by-step hand-holding, and expect to be trusted to fill in gaps (list
comprehensions, standard library lookups, reading an API's docs yourself)
without everything being pre-chewed.

---

## 6. Quick file index

| File | What it is |
|---|---|
| `PROJECT_PLAN.md` | Original planning doc — checklist, gotchas log, quiz questions |
| `PIPELINE_OVERVIEW.md` | This file — the why, read when lost |
| `API_SCRIPT_REVIEWER.md` | The 5-question design framework for any API-pulling script |
| `SQLITE_REVIEWER.md` | How `load_to_sqlite.py` was designed |
| `REVIEWS_REVIEWER.md` | Design guide for the reviews script (current task) |
| `get_full_catalog.py` | Stage 1 — done |
| `get_app_details.py` | Stage 3 — done |
| `load_to_sqlite.py` | Stage 8 (partial) — done |
| `full_catalog.json` | Stage 1 output, 178,276 apps |
| `game_details.jsonl` | Stage 3 output (has known dupes, see §4) |
| `steam_data.db` | Stage 8 output, `games` table, 168,986 rows |

---

## 7. Pending quiz questions (from `PROJECT_PLAN.md`, unanswered)

**SQLite Reviewer** (Q1 done): why must columns be defined up front; why
nested dicts can't go in one column; the actual danger of f-string SQL; what
`PRIMARY KEY` protects against; what `conn.commit()` does and the risk of
forgetting it.

**API Script Reviewer** (none answered yet): pagination vs. per-item loop —
name which script uses which; the actual rule for when checkpointing is
needed; what breaks if a 4-day no-checkpoint script crashes on day 3; why
each request is wrapped in try/except; the sleep-value math for a 200
requests/5 minutes limit.
