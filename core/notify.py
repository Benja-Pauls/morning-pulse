"""Shared notification system for Daily Pulse magazines."""

import os
import requests


def send_pushover(title, message, url=None):
    """Send a Pushover push notification."""
    token = os.environ.get("PUSHOVER_API_TOKEN")
    user = os.environ.get("PUSHOVER_USER_KEY")
    if not token or not user:
        return False
    data = {"token": token, "user": user, "title": title, "message": message}
    if url:
        data["url"] = url
        data["url_title"] = "Read Full Edition"
    resp = requests.post("https://api.pushover.net/1/messages.json", data=data)
    return resp.status_code == 200


def send_imessage(message, to_number=None):
    """Send an iMessage via macOS Messages app."""
    import subprocess

    to_num = to_number or os.environ.get("NOTIFY_TO_NUMBER")
    if not to_num:
        return False

    escaped = message.replace("\\", "\\\\").replace('"', '\\"')
    applescript = f'''
tell application "Messages"
    set targetService to 1st service whose service type = iMessage
    set targetBuddy to buddy "{to_num}" of targetService
    send "{escaped}" to targetBuddy
end tell
'''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, timeout=30,
        )
        return result.returncode == 0
    except Exception:
        return False
