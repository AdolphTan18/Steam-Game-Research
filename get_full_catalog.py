from dotenv import load_dotenv
import os
import time
import json
import requests

load_dotenv()
API_KEY = os.environ.get("STEAM_API_KEY")

if not API_KEY:
    raise RuntimeError("STEAM_API_KEY not found. Check your .env file.")

url = "https://api.steampowered.com/IStoreService/GetAppList/v1/"

all_apps = []       # the big pile we're building up, box by box
last_appid = 0       # 0 means "start from the very beginning"
have_more = True     # we don't know yet if there's more, so assume yes
box_number = 1

while have_more:
    params = {
        "key": API_KEY,
        "max_results": 50000,
        "include_games": True,
        "include_dlc": False,
        "include_software": False,
        "include_videos": False,
        "include_hardware": False,
        "last_appid": last_appid,
    }

    response = requests.get(url, params=params)

    if response.status_code != 200 or "json" not in response.headers.get("content-type", ""):
        print("Something went wrong. Status:", response.status_code)
        print(response.text[:300])
        break

    data = response.json()["response"]
    apps = data["apps"]
    all_apps.extend(apps)

    print(f"Box {box_number}: got {len(apps)} apps. Total so far: {len(all_apps)}")

    have_more = data.get("have_more_results", False)
    last_appid = data.get("last_appid", 0)
    box_number += 1

    time.sleep(1)  # be a polite guest, not a rude one

print(f"\nDone. Total apps collected: {len(all_apps)}")

with open("full_catalog.json", "w", encoding="utf-8") as f:
    json.dump(all_apps, f)

print("Saved to full_catalog.json")
