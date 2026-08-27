import json
import time
import os
import requests

CATALOG_FILE = "full_catalog.json"
CHECKPOINT_FILE = "game_details.jsonl"

# TEST_LIMIT caps how many NEW games we process this run.
# None = no cap, process everything remaining (the real run).
TEST_LIMIT = None

SLEEP_SECONDS = 2.0  # be extra polite — stay well under Steam's rate limit


def load_catalog():
    with open(CATALOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_already_done():
    """Read the checkpoint file, return the set of appids we've already saved."""
    done = set()
    if not os.path.exists(CHECKPOINT_FILE):
        return done
    with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            done.add(row["appid"])
    return done

def fetch_details(appid):
    url = "https://store.steampowered.com/api/appdetails"
    params = {"appids": appid}
    response = requests.get(url, params=params, timeout=10)

    if response.status_code != 200:
        return {"appid": appid, "success": False, "error": f"status {response.status_code}"}

    try:
        payload = response.json()
    except ValueError:
        return {"appid": appid, "success": False, "error": "not JSON"}

    entry = payload.get(str(appid))
    if not entry or not entry.get("success"):
        return {"appid": appid, "success": False, "error": "no data"}

    data = entry["data"]
    return {
        "appid": appid,
        "success": True,
        "name": data.get("name"),
        "type": data.get("type"),
        "is_free": data.get("is_free"),
        "price_overview": data.get("price_overview"),
        "release_date": data.get("release_date"),
    }


def main():
    catalog = load_catalog()
    already_done = load_already_done()
    remaining = len(catalog) - len(already_done)
    est_hours = (remaining * SLEEP_SECONDS) / 3600
    print(f"Catalog has {len(catalog)} apps total. Already done: {len(already_done)}. "
          f"Remaining: {remaining} (est. {est_hours:.1f} hours at current pace).")

    processed_this_run = 0
    start_time = time.monotonic()

    with open(CHECKPOINT_FILE, "a", encoding="utf-8") as f:
        for app in catalog:
            appid = app["appid"]

            if appid in already_done:
                continue

            if TEST_LIMIT is not None and processed_this_run >= TEST_LIMIT:
                print(f"Hit TEST_LIMIT of {TEST_LIMIT}. Stopping this run.")
                break

            try:
                result = fetch_details(appid)
            except requests.exceptions.RequestException as e:
                result = {"appid": appid, "success": False, "error": str(e)}

            f.write(json.dumps(result) + "\n")
            f.flush()  # push it out of Python's buffer and onto the actual disk now

            processed_this_run += 1

            if processed_this_run % 50 == 0:
                elapsed_min = (time.monotonic() - start_time) / 60
                left = remaining - processed_this_run
                eta_hours = (left * SLEEP_SECONDS) / 3600
                print(f"[{processed_this_run}/{remaining}] {elapsed_min:.1f} min elapsed, "
                      f"~{eta_hours:.1f} hours remaining. Last: {result.get('name', result.get('error'))}")

            time.sleep(SLEEP_SECONDS)

    print(f"\nDone this run. Processed {processed_this_run} new games.")


if __name__ == "__main__":
    main()
