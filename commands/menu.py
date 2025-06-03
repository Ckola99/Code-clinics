import json
import os

SESSION_FILE = "session.json"

def load_session():
    if not os.path.exists(SESSION_FILE):
        return None
    with open(SESSION_FILE, "r") as f:
        return json.load(f)

def run(args):
    session = load_session()

    if not session or not session.get("logged_in"):
        print("❌ Not logged in. Please login first.")
        return

    role = session.get("role")
    print(f"\n📋 Logged in as: {role.upper()}\nAvailable commands:")

    if role == "student":
        print("""
  🔹 book --slot-id <id>         Book a Code Clinic slot
  🔹 view --free                 View available slots
  🔹 view --mine                 View your bookings
  🔹 cancel --slot-id <id>       Cancel your booking
  🔹 logout                      Log out
""")
    elif role == "volunteer":
        print("""
  🔹 volunteer --slot-id <id>    Sign up to volunteer
  🔹 view --all                  View all slots
  🔹 view --mine                 View your slots
  🔹 cancel --slot-id <id>       Cancel your volunteer slot
  🔹 logout                      Log out
""")
    else:
        print("❌ Unknown role.")
