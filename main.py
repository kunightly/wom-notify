if not active_players:
    print("No activity for any tracked player. Skipping Discord notification.")

    telegram_message = "No activity to report."

    print("Sending Telegram reset notification...")
    send_gmt_message(telegram_message)

    print("Done.")
    return