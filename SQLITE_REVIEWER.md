# SQLite Reviewer — read this, then build the script yourself

## The big picture (5 steps)

Getting data from `game_details.jsonl` (index cards) into `steam_data.db`
(a spreadsheet) always follows the same 5 steps, in this order:

1. **Connect** — open (or create) the database file
2. **Define the table** — decide the spreadsheet's column names, once
3. **Read the source data** — open the jsonl file, one line at a time
4. **Insert each row** — for every index card, put its info into the spreadsheet
5. **Save and close** — make the changes permanent

That's it. Every database script you ever write follows roughly this shape.
Let's go through each step.

---

## Step 1 — Connect

```python
import sqlite3
conn = sqlite3.connect("steam_data.db") 
```

Small words: `sqlite3` is a toolkit for talking to SQLite databases — it comes
built into Python, no installing anything. `.connect("filename")` opens that
file as a database. If the file doesn't exist yet, it gets created empty.
`conn` (short for "connection") is now your handle to talk to that database —
every future step uses `conn`.

---

## Step 2 — Define the table (the schema)

A table needs fixed column names decided in advance, like headers on a
spreadsheet. Look at one line from `game_details.jsonl`:

```json
{"appid": 10, "success": true, "name": "Counter-Strike", "type": "game",
 "is_free": false, "price_overview": {"currency": "PHP", "initial": 28995,
 "final": 28995, ...}, "release_date": {"coming_soon": false, "date": "1 Nov, 2000"}}
```

**Question to answer yourself:** looking at that, what column names would you
want in your table? Some fields are simple (`appid`, `name`, `type`) — those
map to one column each, easy. But `price_overview` and `release_date` are
*nested* — boxes inside the box. You can't put a whole nested box into one
spreadsheet cell; you have to reach inside and pull out the specific piece
you want (e.g. `price_overview["currency"]`, `price_overview["initial"]`).

The SQL to define a table looks like this shape (not copy-paste — think about
what columns YOU need based on the data above):

```sql
CREATE TABLE IF NOT EXISTS games (
    appid INTEGER PRIMARY KEY,
    name TEXT,
    ...
)
```

Small words:
- `INTEGER`, `TEXT` — every column has a declared type, like "this column only
  holds whole numbers" or "this column holds words."
- `PRIMARY KEY` — marks one column as the unique ID for each row. No two rows
  can share the same `appid` — the database enforces this for you.
- `IF NOT EXISTS` — so running the script twice doesn't error out on "table
  already there."

To actually run this SQL from Python: `conn.execute("...")`.

---

## Step 3 — Read the source data, one line at a time

You already know this pattern from `load_already_done()` in
`get_app_details.py` — opening a file and looping over its lines, parsing
each with `json.loads()`. Same exact pattern here. If you don't remember it,
go peek at that function specifically (just that one, not the whole file) —
recognizing a pattern you've already used is a real skill, not cheating.

---

## Step 4 — Insert each row

This is the step with the trickiest new idea: **placeholders**.

You might expect something like:
```python
conn.execute(f"INSERT INTO games VALUES ({appid}, {name})")
```
**Don't do this.** Gluing values directly into the SQL text is a real
security hole (called SQL injection) and also just breaks easily (what if a
game's name contains a quote mark?).

Instead, SQLite lets you write the SQL with `?` placeholders, and hand the
actual values in *separately*, as a tuple:
```python
conn.execute("INSERT INTO games (appid, name) VALUES (?, ?)", (appid, name))
```
Small words: the first `?` gets filled with the first item in the tuple, the
second `?` with the second item, in order. The database handles inserting
them safely — you never build the SQL text by hand-mixing in real data.

**Question to think about:** your table has 9 columns (from Step 2). How many
`?` marks does your `INSERT` need, and what order should the tuple's values
be in?

**Also think about:** not every row in the jsonl file was a success — some
have `"success": false` from failed API calls. What should your loop do
before trying to insert those?

---

## Step 5 — Save and close

```python
conn.commit()
conn.close()
```
Small words: up until `commit()`, your changes exist only in a temporary
working area — `commit()` is the "okay, actually save this for real" moment.
`close()` releases the file so nothing stays locked.

---

## Now build it yourself

Using the 5 steps above, write `load_to_sqlite.py`. Rough skeleton to fill in
(not working code — a map of what functions you'll probably want):

```python
import json
import sqlite3

# def create_table(conn): ...        <- Step 2
# def load_rows(): ...               <- Step 3 (loop + yield or return a list)
# def main():
#     connect                        <- Step 1
#     create_table(conn)
#     for row in load_rows():        <- Step 3
#         if not successful: skip
#         pull out nested price/release fields
#         conn.execute(INSERT ...)   <- Step 4
#     conn.commit(); conn.close()    <- Step 5
```

Give it a shot. Paste what you write, even if it's incomplete or you're not
sure it's right — that's exactly what we'll go through together next.
