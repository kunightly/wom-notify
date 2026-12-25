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
CHUNK = 100000


def normalize_title(name):
    """Strip year + release tags, keep only the movie title."""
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


def send_chunks(lines):
    chunk = ""
    for line in lines:
        if chunk and len(chunk) + len(line) + 1 > CHUNK:
            send_gmt_message(chunk.strip())
            chunk = ""
        chunk += line + "\n"
    if chunk.strip():
        send_gmt_message(chunk.strip())


def check_tpb():
    try:
        r = requests.get(URL, headers=HEADERS, timeout=30)
        r.raise_for_status()
        data = r.json()[:TOP_N]
    except Exception as e:
        print(f"TPB check failed: {e}")
        return

    if not data:
        print("TPB returned an empty list, skipping.")
        return

    current_names = [t["name"] for t in data]
    previous = load_previous()
    save_current(current_names)

    if previous is None:
        print("TPB baseline saved. No notification on first run.")
        return

    prev_rank = {n: i for i, n in enumerate(previous)}

    lines = ["🎬 Top 10 HD Movies", ""]
    magnet_lines = []
    for i, t in enumerate(data, 1):
        title = normalize_title(t["name"])
        magnet = f"magnet:?xt=urn:btih:{t['info_hash']}"
        magnet_lines.append(f"{i}: {magnet}")
        if t["name"] not in prev_rank:
            mark = "🆕 "
        elif prev_rank[t["name"]] != i - 1:
            mark = "🔼 " if prev_rank[t["name"]] > i - 1 else "🔽 "
        else:
            mark = ""
        lines.append(f"{i}. {mark}{title}")

    with open(MAGNET_FILE, "w") as f:
        f.write("\n".join(magnet_lines))

    send_chunks(lines)


def check_yify():
    """Fetch YTS featured/latest movies and send a simple list."""
    movies = []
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
                    break
        except Exception as e:
            print(f"YIFY check failed on {api_url}: {e}")
            continue

    if not movies:
        print("YIFY returned no movies, skipping.")
        return

    lines = ["🎬 Yify Featured", ""]
    for m in movies[:4]:
        lines.append(m.get("title", "Unknown"))

    send_chunks(lines)