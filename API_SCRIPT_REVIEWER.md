# API Script Reviewer — the thinking behind get_full_catalog.py and get_app_details.py

This isn't about the Python syntax anymore — you've seen that. This is about
the **decision-making process**: the questions you ask yourself *before*
writing any code, that determine what shape the script needs to be. Learn
this framework once, and every future script (reviews, SteamSpy, tags) gets
much easier to design, because you're answering the same questions again.

## The framework — 5 questions, always in this order

### Question 1: What data do I need, and which endpoint gives it to me?

For the catalog: "every app on Steam" → `IStoreService/GetAppList/v1`.
For details: "name/price/date per game" → `store.../api/appdetails`.

Always start here. No code until you know the URL and what it returns.

### Question 2: Does one API call give me everything, or do I need a loop?

This is the fork that decided the whole shape of both scripts. Ask it like
this: **"Is what I need bigger than what one response can hold?"**

- Catalog: you asked for the full ~200k list, but the server capped each
  response at 50,000. One call isn't enough → **you need to loop**.
- Details: appdetails only ever answers for ONE appid per call. You have
  178,276 games → **you need to loop**, once per game.

These are actually two *different kinds* of looping, which is why the two
scripts look different:
- **Pagination loop** (catalog): same question, asked repeatedly, each time
  moving a cursor forward (`last_appid`) until a flag says "no more"
  (`have_more_results`). You're chasing pages of ONE big answer.
- **Per-item loop** (details): a completely separate question asked once for
  EACH of many items (each appid). Not pages of one answer — many small
  independent answers.

**Question for you:** when you build the reviews script later
(`appreviews/{appid}`), which of these two loop shapes do you think it needs?
Think about whether "reviews for one game" is a single small answer, or
something that itself might be paginated.

### Question 3: How many total requests, and how long will that take?

Multiply: (number of loop iterations) × (seconds of delay you need per call).

- Catalog: ~4-5 pages × 1 second delay ≈ under a minute. Fast.
- Details: 178,276 games × 2 seconds ≈ ~99 hours. Slow — days, not minutes.

**This number is what decides everything else.** A script that finishes in a
minute doesn't need to survive a crash gracefully — just rerun it. A script
that takes 4 days absolutely does.

### Question 4: Given the time estimate, does this need checkpointing?

Rule of thumb: if a script's runtime is longer than you'd comfortably restart
from zero, it needs to save its progress as it goes, not just at the end.

- Catalog (under a minute): fine to hold everything in memory and write the
  whole file once at the end (`json.dump` after the loop finishes).
- Details (4 days): absolutely needs to write each result to disk
  immediately (one line at a time, `.jsonl`), and needs to read "what's
  already done" back in at startup so a restart doesn't repeat work.

This single question — "how long would I be annoyed to lose?" — is really
the whole reason the two scripts are built so differently, even though both
are "pull data from an API in a loop."

### Question 5: What can go wrong per request, and how do I not let it kill the whole run?

- Always check `status_code` and `content-type` before trusting `.json()`
  (you already internalized this — the `/zen` bug taught it).
- In a loop that runs thousands of times, ONE bad request (a timeout, a
  weird game with missing data) must not crash everything after it. That's
  why `fetch_details()` is wrapped in a `try/except` inside the loop — a
  single failure gets logged as a failed row and the loop moves on, instead
  of stopping dead at game #40,000 out of 178,276.

## Side-by-side comparison

| Question | get_full_catalog.py | get_app_details.py |
|---|---|---|
| Loop shape | Pagination (same big answer, in pages) | Per-item (many small independent answers) |
| Estimated runtime | Under a minute | ~4 days |
| Checkpointing needed? | No — save once at the end | Yes — save per row, resumable |
| Rate limit handling | Small delay between pages | Deliberate delay per game, sized to the stated limit |
| Error handling | If one page fails, the whole run stops (acceptable — it's fast, just rerun) | One game's failure must NOT stop the other 178,275 |

## Practice — think it through, don't code yet

Sketch the design for the **reviews script** using the 5 questions above.
Write your answers in plain English, not Python:

1. What endpoint, what does it return?
2. Pagination loop, per-item loop, or both?
3. Rough total requests and estimated runtime (reuse the ~178k games count)?
4. Does it need checkpointing? Why or why not?
5. What's one thing that could go wrong per request, and how should the loop
   handle it without dying?

Answer these five, and you'll basically already have the design for the next
script before writing a single line of code.
