from config import PLAYERS
from wom import update_all, get_daily_gains
from formatter import build_embed, has_activity
from discord_webhook import send_embed
from telegram import send_gmt_message
from tpb_watch import check_tpb, check_yify


def main():
    try:
        check_tpb()
    except Exception as e:
        print(f"TPB check failed: {e}")

    try:
        check_yify()
    except Exception as e:
        print(f"YIFY check failed: {e}")

    print("Updating players...")
    update_all(PLAYERS)

    results = {}

    for player in PLAYERS:
        print(f"Fetching gains for {player}")
        try:
            results[player] = get_daily_gains(player)
        except Exception as e:
            print(f"Failed to fetch gains for {player}: {e}")

    active_players = [
        player for player, data in results.items()
        if has_activity(data)
    ]

    if not active_players:
        print("No activity for any tracked player. Skipping Discord notification.")

        telegram_message = "No activity to report."

        print("Sending Telegram reset notification...")
        send_gmt_message(telegram_message)

        print("Done.")
        return

    embed = build_embed(results)

    print("Sending Discord message...")
    send_embed(embed)

    if len(active_players) == 1:
        telegram_message = f"Activity from {active_players[0]}."
    else:
        telegram_message = (
            f"Activity from {' and '.join(active_players)}."
        )

    print("Sending Telegram reset notification...")
    send_gmt_message(telegram_message)

    print("Done.")


if __name__ == "__main__":
    main()