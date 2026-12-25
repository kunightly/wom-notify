import subprocess
from config import VERSION


def send_gmt_message(message):
    """Send a Telegram message."""
    full_message = f"⏰ 00:00 GMT | wom-notify v{VERSION}\n{message}\n"
    try:
        subprocess.run(
            ["/usr/local/bin/hermes", "send", "--to", "telegram", full_message],
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        )
        print("Telegram message sent.")
    except subprocess.CalledProcessError as e:
        print("Failed to send Telegram message.")
        print(e.stderr)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"Failed to send Telegram message: {e}")