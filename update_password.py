import json
import os

USERS_FILE = "users.json"
SESSION_FILE = "session.json"

def load_json_file(file_path):
    """Load JSON data from a file, returning an empty list or None if the file does not exist."""
    if not os.path.exists(file_path):
        return [] if file_path == USERS_FILE else None
    with open(file_path, "r") as f:
        return json.load(f)

def save_json_file(file_path, data):
    """Save JSON data to a file with indentation for readability."""
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

def run(args):
    """Run the password update process based on command-line arguments."""
    session = load_json_file(SESSION_FILE)
    if not session or not session.get("logged_in"):
        print("❌ You must be logged in to update your password.")
        return

    if "--new" not in args or "--current" not in args:
        print("Usage: python3 main.py update_password --current <old_pwd> --new <new_pwd>")
        return

    try:
        current_pwd = args[args.index("--current") + 1]
        new_pwd = args[args.index("--new") + 1]
    except (ValueError, IndexError):
        print("❌ Invalid command format.")
        return

    users = load_json_file(USERS_FILE)
    for user in users:
        if user["email"] == session["email"]:
            if user["password"] != current_pwd:
                print("❌ Current password is incorrect.")
                return
            user["password"] = new_pwd
            save_json_file(USERS_FILE, users)
            print("✅ Password updated successfully.")
            return

    print("❌ User session invalid or user not found.")
