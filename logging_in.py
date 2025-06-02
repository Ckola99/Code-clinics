# clinic/commands/login.py
import json
import os

USERS_FILE = "users.json"
SESSION_FILE = "session.json"

def load_users():
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_session(user):
    session_data = {
        "email": user["email"],
        "role": user["role"],
        "logged_in": True
    }
    with open(SESSION_FILE, "w") as f:
        json.dump(session_data, f, indent=2)

def run(args):
    if "--user" not in args or "--password" not in args:
        print("Usage: ./clinic login --user <email> --password <pwd>")
        return

    try:
        user_index = args.index("--user") + 1
        pwd_index = args.index("--password") + 1
        email = args[user_index]
        password = args[pwd_index]
    except (ValueError, IndexError):
        print("Invalid command format.")
        return

    users = load_users()
    for user in users:
        if user["email"] == email and user["password"] == password:
            save_session(user)
            print(f"Login successful as {user['role']}.")
            return

    print("Login failed: Invalid credentials.")
