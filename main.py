from config import PLAYERS
from wom import update_all, get_daily_gains
from formatter import build_embed, has_activity
from discord_webhook import send_embed
from telegram import send_gmt_message
from tpb_watch import get_movies_message


def main():
    # Message 1: header only
    print("Sending version header...")
    send_gmt_message("", header=True)

    # Message 2: TPB + YIFY
    print("Sending movie list...")
    try:
        msg = get_movies_message()
        if msg:
            send_gmt_message(msg, header=False)
        else:
            print("No movie list to send.")
    except Exception as e:
        print(f"Movies check failed: {e}")

    # Message 3: OSRS
    print("Sending OSRS activity...")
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
        send_gmt_message("OSRS Activity:\n\nNo activity to report.", header=False)
        print("Done.")
        return

    embed = build_embed(results)
    print("Sending Discord message...")
    send_embed(embed)

    if len(active_players) == 1:
        telegram_message = f"Activity from {active_players[0]}."
    else:
        telegram_message = f"Activity from {' and '.join(active_players)}."

    send_gmt_message(f"OSRS Activity:\n\n{telegram_message}", header=False)
    print("Done.")


if __name__ == "__main__":
    main()