import json
import os
import re
import requests
from telegram import send_gmt_message

URL = "https://apibay.org/precompiled/data_top100_207.json"
YTS_APIS = (
    "https://movies-api.accel.li/api/v2/list_movies.json",
    "https://yts.gg/api/v2/list_movies.json",
)
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tpb_top10_state.json")
MAGNET_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tpb_magnets.txt")
HEADERS = {"User-Agent": "Knightly-WOM-Notify/1.0"}
TOP_N = 10


def normalize_title(name):
    m = re.search(r'[\(\[\s._](19|20)\d{2}[\)\]\s._\[]', name)
    title = name[:m.start()] if m else name
    return re.sub(r'[\s._]+', ' ', title).strip(' ._-') or name


def load_previous():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def save_current(names):
    with open(STATE_FILE, "w") as f:
        json.dump(names, f)


def fetch_yify():
    for api_url in YTS_APIS:
        try:
            r = requests.get(
                api_url,
                params={"limit": 4, "sort_by": "date_added", "order_by": "desc"},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=30,
            )
            r.raise_for_status()
            payload = r.json()
            if payload.get("status") == "ok":
                movies = payload.get("data", {}).get("movies", [])
                if movies:
                    return [m.get("title", "Unknown") for m in movies[:4]]
        except Exception as e:
            print(f"YIFY check failed on {api_url}: {e}")
    return []


def check_tpb():
    # ---- TPB ----
    try:
        r = requests.get(URL, headers=HEADERS, timeout=30)
        r.raise_for_status()
        data = r.json()[:TOP_N]
    except Exception as e:
        print(f"TPB check failed: {e}")
        data = []

    lines = []
    if data:
        current_names = [t["name"] for t in data]
        previous = load_previous()
        save_current(current_names)

        if previous is None:
            print("TPB baseline saved. No notification on first run.")
        else:
            prev_rank = {n: i for i, n in enumerate(previous)}
            lines.append("🎬 Top 10 HD Movies")
            lines.append("")
            magnet_lines = []
            for i, t in enumerate(data, 1):
                title = normalize_title(t["name"])
                magnet_lines.append(f"{i}: magnet:?xt=urn:btih:{t['info_hash']}")
                if t["name"] not in prev_rank:
                    mark = "🆕 "
                elif prev_rank[t["name"]] != i - 1:
                    mark = "🔼 " if prev_rank[t["name"]] > i - 1 else "🔽 "
                else:
                    mark = ""
                lines.append(f"{i}. {mark}{title}")
            with open(MAGNET_FILE, "w") as f:
                f.write("\n".join(magnet_lines))

    # ---- YIFY ----
    yify = fetch_yify()
    if yify:
        if lines:
            lines.append("")
        lines.append("🎬 Yify Featured")
        lines.append("")
        lines.extend(yify)

    if lines:
        send_gmt_message("\n".join(lines).strip())


def check_yify():
    # kept for main.py compatibility; actual work done in check_tpb
    pass