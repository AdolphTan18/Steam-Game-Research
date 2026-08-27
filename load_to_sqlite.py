import json
import sqlite3

CHECKPOINT_FILE = "game_details.jsonl"

conn = sqlite3.connect("steam_data.db")

def create_table(conn):
    conn.execute(""" Create table if not exists games
    (appid integer primary key,
    game_title TEXT,
    type TEXT,
    is_free INTEGER,
    currency TEXT,
    price_initial INTEGER,
    price_final INTEGER,
    release_date TEXT,
    coming_soon INTEGER
    )
    """)

def load_rows():
    rows = []
    skipped = 0
    with open(CHECKPOINT_FILE, "r", encoding="utf-8") as banana:
        for line in banana:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                skipped += 1
                continue
            rows.append(row)
    if skipped:
        print(f"Skipped {skipped} corrupted line(s) that weren't valid JSON.")
    return rows

def main():
    create_table(conn)
    for row in load_rows():
        if not row["success"]:
            continue
        price = row.get("price_overview") or {}
        release = row.get("release_date") or {}
        values = (
            row["appid"],
            row.get("name"),
            row.get("type"),
            int(bool(row.get("is_free"))),
            price.get("currency"),
            price.get("initial"),
            price.get("final"),
            release.get("date"),
            int(bool(release.get("coming_soon"))),
        )

        conn.execute(
            "INSERT OR REPLACE INTO games "
            "(appid, game_title, type, is_free, currency, price_initial, price_final, release_date, coming_soon) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            values,
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
