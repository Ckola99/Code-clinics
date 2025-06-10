import sys
import time
from login import *

def guide_user():
    print("""
====================================
🤖 WELCOME TO CODE CLINICS
====================================

To login or create a new account, use this format:
📌 python clinic.py --login <email> --password <your_password>

To exit:
📌 python clinic.py --exit
""")

def prompt_role():
    print("\nAre you a:")
    print("1. Student")
    print("2. Volunteer")
    choice = input("Enter 1 or 2: ").strip()
    return "student" if choice == "1" else "volunteer" if choice == "2" else None

def show_role_menu(role):
    print(f"\n📋 Logged in as: {role.upper()}")
    if role == "student":
        print("""
🔹 book --slot-id <id>       Book a Code Clinic slot
🔹 view --free               View available slots
🔹 view --mine               View your bookings
🔹 cancel --slot-id <id>     Cancel your booking
🔹 logout                    Log out
""")
    elif role == "volunteer":
        print("""
🔹 volunteer --slot-id <id>  Sign up to volunteer
🔹 view --all                View all slots
🔹 view --mine               View your slots
🔹 cancel --slot-id <id>     Cancel your volunteer slot
🔹 logout                    Log out
""")
    else:
        print("❌ Unknown role.")

def main():
    if '--exit' in sys.argv:
        print("👋 Exiting. Goodbye!")
        sys.exit()

    if '--login' in sys.argv and '--password' in sys.argv:
        try:
            email_index = sys.argv.index('--login') + 1
            pwd_index = sys.argv.index('--password') + 1
            email = sys.argv[email_index]
            password = sys.argv[pwd_index]

            users = load_users()
            existing_user = next((u for u in users if u["email"] == email), None)

            if not existing_user:
                print("🔐 Creating new account...")
                role = prompt_role()
                if not role:
                    print("❌ Invalid role. Exiting.")
                    return
                new_user = {"email": email, "password": password, "role": role}
                save_users(new_user)
                save_session(new_user)
                print(f"✅ Account created and logged in as {role}.")
                show_role_menu(role)
            else:
                login_msg = login_user(email, password)
                print(login_msg)
                if "successful" in login_msg:
                    session = load_session()
                    show_role_menu(session["role"])
        except (IndexError, ValueError):
            print("❌ Please provide both --login and --password arguments properly.")
    else:
        guide_user()

if __name__ == "__main__":
    main()
