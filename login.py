import json
import os
import random
import string

USERS_FILE = "users.json"
SESSION_FILE = "session.json"

def load_users():
    """Load users from the JSON file."""
    if not os.path.exists(USERS_FILE):
        print("❌ Users file not found.")
        return []
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    """Save users to the JSON file."""
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def save_session(user):
    """Save the user session to a JSON file."""
    session_data = {
        "email": user["email"],
        "role": user["role"],
        "logged_in": True
    }
    with open(SESSION_FILE, "w") as f:
        json.dump(session_data, f, indent=2)

def generate_random_password(length=8):
    """Generate a random password of specified length."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def is_student_email(email):
    """Check if the email belongs to a student."""
    return email.endswith("@wethinkcode.co.za")

def is_volunteer_email(email):
    """Check if the email belongs to a volunteer."""
    return email.endswith("@wethinkcode.co.za") or email.endswith("@campusteam.co.za")

def find_user(users, email):
    """Find a user by email in the list of users."""
    return next((user for user in users if user["email"] == email), None)

def register_new_student(users, email):
    """Register a new student and return the temporary password."""
    print("🆕 New student detected. Creating a temporary password.")
    temp_password = generate_random_password()
    print(f"Your temporary password is: {temp_password}")
    print("Please login again with this password and set a new one.")

    new_user = {
        "email": email,
        "password": temp_password,
        "role": "student",
        "confirmed": False
    }
    users.append(new_user)
    save_users(users)
    return temp_password

def handle_student_login(users,user, password):
    """Handle login for existing students."""
    if not user.get("confirmed", False):
        print("⚠️  First time login detected. Please confirm your registration and set a new password.")
        user["confirmed"] = True  # Mark as confirmed on first successful login
        save_users(users)
        print("✅ Registration confirmed. Please update your password using:")
        print("   python3 main.py update_password --current <temp_pwd> --new <your_new_pwd>")
        return False

    save_session(user)
    print(f"✅ Login successful as student {user['email']}.")
    return True

def handle_login(args):
    """Main login handler."""
    if "--user" not in args or "--password" not in args:
        print("Usage: python3 main.py login --user <email> --password <pwd>")
        return

    try:
        user_index = args.index("--user") + 1
        pwd_index = args.index("--password") + 1
        email = args[user_index].lower()
        password = args[pwd_index]
    except (ValueError, IndexError):
        print("❌ Invalid command format.")
        return

    users = load_users()
    user = find_user(users, email)

    if is_student_email(email):
        if user is None:
            register_new_student(users, email)
            return

        if user["role"] != "student":
            print("❌ Role mismatch. Access denied.")
            return

        if password == user["password"]:
            handle_student_login(users,user, password)
        else:
            print("❌ Incorrect password. Please try again.")
        return

    elif is_volunteer_email(email):
        if user is None:
            print("❌ Volunteer not found. New volunteer registration is not allowed.")
            return

        if user["role"] != "volunteer":
            print("❌ Role mismatch. Access denied.")
            return

        if password == user["password"]:
            save_session(user)
            print(f"✅ Login successful as volunteer {user['email']}.")
        else:
            print("❌ Incorrect password. Please try again.")
        return

    print("❌ Invalid email domain.")

def run(args):
    """Entry point for the application."""
    handle_login(args)
