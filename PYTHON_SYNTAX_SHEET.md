# Python Syntax Sheet — everything used in this project so far

Organized by category. Each entry: the syntax, what it means, where you've
actually used it in this project.

## Variables & data types

| Syntax | Meaning | Example from this project |
|---|---|---|
| `x = 5` | Assignment — store a value in a name | `SLEEP_SECONDS = 2.0` |
| `"text"` | String (`str`) — text, always in quotes | `"game_details.jsonl"` |
| `5`, `28995` | Integer (`int`) — whole number | `price_initial` |
| `2.0` | Float — decimal number | `SLEEP_SECONDS = 2.0` |
| `True` / `False` | Boolean — yes/no. Note: SQLite has no real boolean, stored as `0`/`1` | `is_free` |
| `None` | "Nothing here" — Python's version of empty/missing | `os.environ.get("STEAM_API_KEY")` returns this if unset |

## Collections

| Syntax | Meaning | Example |
|---|---|---|
| `[]` | List — ordered items, access by position (`list[0]`) | `all_apps = []` |
| `{}` (as data) | Dictionary (`dict`) — labeled fields, access by key (`row["appid"]`) | every parsed JSON row |
| `set()` | Set — like a list but no duplicates, fast "is X in here?" checks | `already_done = set()` |
| `list.append(x)` | Add ONE item to the end of a list | `rows.append(row)` |
| `list.extend(other_list)` | Glue two WHOLE lists together | `all_apps.extend(apps)` |
| `set.add(x)` | Add one item to a set | `done.add(row["appid"])` |
| `dict.get(key, default)` | Safely read a dict key — returns `default` instead of crashing if missing | `data.get("have_more_results", False)` |

## Loops

| Syntax | Meaning | Used for |
|---|---|---|
| `for item in collection:` | Loop a KNOWN number of times, over items you already have | Per-item loops (`get_app_details.py`) |
| `while condition:` | Loop an UNKNOWN number of times, until condition becomes False | Pagination loops (`get_full_catalog.py`) |
| `continue` | Skip the rest of this loop pass, jump to the next one | Skipping blank lines when reading files |
| `break` | Exit the loop entirely, right now | Stopping when `TEST_LIMIT` was hit |

## Functions

| Syntax | Meaning |
|---|---|
| `def name(param):` | Define a reusable function |
| `return value` | Hand a value back to whoever called the function |
| `if __name__ == "__main__":` | "Only run this if the file was run directly" — standard boilerplate |

## Files

| Syntax | Meaning |
|---|---|
| `open(file, mode, encoding="utf-8")` | Open a file. See the modes table already in `PROJECT_PLAN.md` (`r`/`w`/`a`/`x`) |
| `with open(...) as f:` | Auto-closes the file when the block ends, even on error |
| `for line in f:` | Loop over a file one line at a time |
| `f.write(text)` | Write text to a file |
| `f.flush()` | Force-save right now, don't wait in the buffer |
| `line.strip()` | Remove whitespace/newlines from both ends of a string |

## Working with JSON

| Syntax | Meaning |
|---|---|
| `import json` | Load the built-in JSON toolkit |
| `json.loads(text)` | Parse a JSON string INTO a Python dict |
| `json.dumps(obj)` | Convert a Python dict/list INTO a JSON string |
| `json.dump(obj, f)` | Convert AND write directly to a file in one step |

## HTTP requests

| Syntax | Meaning |
|---|---|
| `import requests` | Load the requests library (installed via pip, not built-in) |
| `requests.get(url, params=dict)` | Send a GET request with query parameters |
| `response.status_code` | The 3-digit verdict (200, 404, 503...) |
| `response.headers.get("content-type")` | Check what kind of data came back |
| `response.json()` | Parse the response body as JSON — only safe after checking status/content-type |
| `response.text` | The raw response body as plain text |

## SQLite

| Syntax | Meaning |
|---|---|
| `import sqlite3` | Built-in, no install needed |
| `sqlite3.connect("file.db")` | Open (or create) a database file |
| `conn.execute("SQL...")` | Run a SQL command |
| `conn.execute("...?...", (value,))` | Parameterized query — safe way to insert real data |
| `CREATE TABLE IF NOT EXISTS` | Define a table's columns, safely re-runnable |
| `INSERT OR REPLACE INTO` | Insert a row, or overwrite if the key already exists |
| `conn.commit()` | Actually save changes permanently |
| `conn.close()` | Release the file |

## Other

| Syntax | Meaning |
|---|---|
| `import os` | Built-in toolkit for talking to the operating system |
| `os.environ.get("VAR")` | Read an environment variable |
| `os.path.exists(path)` | Check if a file/folder exists |
| `import time` | Built-in time toolkit |
| `time.sleep(seconds)` | Pause execution |
| `time.monotonic()` | A clock that only counts up, good for measuring elapsed time |
| `from dotenv import load_dotenv` | Load secrets from a `.env` file |
| `f"text {variable}"` | f-string — insert a variable's value directly into text |
| `x % y` | Modulo — remainder after division. `x % 50 == 0` is true every 50th number |
| `try: ... except Exception as e:` | Catch an error instead of crashing |

---

## External resources — read/watch before continuing

**Python fundamentals (if you want a structured pass over everything above):**
- [freeCodeCamp: Learn Python - Full Course for Beginners (YouTube)](https://www.classcentral.com/course/youtube-learn-python-full-course-for-beginners-tutorial-57873) — covers loops, dicts, functions, files, with small projects, not just isolated demos
- [Scrimba: Learn Python](https://scrimba.com/articles/best-free-python-courses-for-beginners-in-2026/) — interactive, you edit code directly in the browser instead of just watching

**pandas (Stage 2 of our plan, coming up soon):**
- [Keith Galli: Complete Python Pandas Data Science Tutorial (YouTube)](https://www.youtube.com/playlist?list=PLUaB-1hjhk8GZOuylZqLz-Qt9RIdZZMBE) — one of the most-watched, well-regarded pandas walkthroughs
- **Important, current caveat:** pandas 3.0 shipped in January 2026 and changed some core behavior. Most existing tutorials (including likely this one) predate it — the fundamentals still hold, but if something you watch doesn't match what you see on your screen, that version gap is the first thing to suspect, not your own mistake.

Read/watch these when we actually reach that stage — no rush to consume them all before continuing today's SQLite work.
