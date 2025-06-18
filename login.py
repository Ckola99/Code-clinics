import json
import os
import subprocess

USERS_FILE = "users.json"
SESSION_FILE = "session.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r") as f:
        try:
            users = json.load(f)
            if isinstance(users, list) and all(isinstance(u, dict) for u in users):
                return users
            else:
                print("❌ Corrupt users.json. Resetting.")
                return []
        except json.JSONDecodeError:
            print("❌ Error decoding users.json. Resetting.")
            return []

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def save_session(user):
    session_data = {
        "email": user["email"],
        "role": user["role"],
        "logged_in": True
    }
    with open(SESSION_FILE, "w") as f:
        json.dump(session_data, f, indent=2)

def load_session():
    if not os.path.exists(SESSION_FILE):
        return None
    with open(SESSION_FILE, "r") as f:
        return json.load(f)

def login_user(email, password):
    users = load_users()

    for user in users:
        if user["email"] == email:
            if user["password"] == password:
                if "role" not in user or not user["role"]:
                    print("👤 No role found. Please select your role:")
                    print("1. Student")
                    print("2. Volunteer")
                    role_input = input("Enter 1 or 2: ").strip()
                    if role_input == "1":
                        user["role"] = "student"
                    elif role_input == "2":
                        user["role"] = "volunteer"
                    else:
                        return "❌ Invalid role choice."
                    save_users(users)
                save_session(user)
                return "✅ Login successful."
            else:
                return "❌ Incorrect password."

    # If not found, create new user
    print("🆕 No account found. Creating a new user...")
    print("Please select your role:")
    print("1. Student")
    print("2. Volunteer")
    role_input = input("Enter 1 or 2: ").strip()
    if role_input == "1":
        role = "student"
    elif role_input == "2":
        role = "volunteer"
    else:
        return "❌ Invalid role choice."

    new_user = {"email": email, "password": password, "role": role}
    users.append(new_user)
    save_users(users)
    save_session(new_user)
    return "✅ Login created."

if __name__ == "__main__":
    email = input("📧 Enter your email: ").strip()
    password = input("🔑 Enter your password: ").strip()
    result = login_user(email, password)
    print(result)

    if "successful" in result or "created" in result:
        # Login succeeded, now launch the menu.py
        subprocess.run(["python3", "menu.py"])
