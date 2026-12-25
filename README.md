# WOM Notify

Automates daily OSRS activity reporting via [Wise Old Man](https://wiseoldman.net/) and posts a formatted Discord report. A daily Telegram digest (via [Hermes](https://github.com/kunightly/hermes)) delivers three messages at 00:00 GMT: a version header, a combined movie list (TPB Top 10 HD + YIFY Featured), and an OSRS activity summary.

## Features

- **TPB Top 10 HD Movies** — tracks daily ranking changes from apibay.org, marks new entries (🆕), rank ups (🔼), and rank downs (🔽), cleans titles, and stores magnet links in `tpb_magnets.txt` for on-demand lookup (`give me magnet N`)
- **YIFY Featured** — lists the 4 most recently added titles from the YTS API
- **OSRS activity** — checks tracked Wise Old Man players for daily XP, boss KC, and clue scroll gains; sends a formatted Discord embed and a short Telegram summary
- **Daily Telegram digest** — 3 messages at 00:00 GMT: version header → movie list → OSRS activity
- **Cron-friendly** — `run.sh` handles git pull, dependency check, and execution

## Installation

```bash
git clone git@github.com:kunightly/wom-notify.git
cd wom-notify
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt