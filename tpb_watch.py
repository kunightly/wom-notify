import json
import os
import re
import requests
from telegram import send_gmt_message

URL = "https://apibay.org/precompiled/data_top100_207.json"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tpb_top10_state.json")
HEADERS = {"User-Agent": "Knightly-WOM-Notify/1.0"}
TOP_N = 10
CHUNK = 3500


def normalize_title(name):
    """Best-effort: strip year + release tags, keep the movie title words."""
    title = re.split(r'[\.\s](19|20)\d{2}[\.\s]', name)[0]
    title = title.replace('.', ' ').replace('_', ' ').strip()
    return title or name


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
    for i, t in enumerate(data, 1):
        title = normalize_title(t["name"])
        magnet = f"magnet:?xt=urn:btih:{t['info_hash']}&dn={t['name']}"
        if t["name"] not in prev_rank:
            mark = "🆕 "
        elif prev_rank[t["name"]] != i - 1:
            mark = "🔼 " if prev_rank[t["name"]] > i - 1 else "🔽 "
        else:
            mark = ""
        lines.append(f"{i}. {mark}{title} ({t['seeders']}🟢)\n   {magnet}")

    send_chunks(lines)