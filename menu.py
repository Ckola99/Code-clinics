import json
import os

SESSION_FILE = "session.json"

def load_session():
    if not os.path.exists(SESSION_FILE):
        return None
    with open(SESSION_FILE, "r") as f:
        return json.load(f)

def show_menu(role):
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

def handle_command(role, command):
    parts = command.strip().split()
    if not parts:
        return True  # No input, just continue

    cmd = parts[0].lower()

    if cmd == "logout":
        print("👋 Logging out...")
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        return False  # Stop menu loop

    if role == "student":
        if cmd == "book" and "--slot-id" in parts:
            idx = parts.index("--slot-id") + 1
            if idx < len(parts):
                slot_id = parts[idx]
                print(f"📅 Booking slot ID {slot_id} for student...")
            else:
                print("❌ Please specify a slot ID after --slot-id.")
        elif cmd == "view":
            if len(parts) > 1:
                if parts[1] == "--free":
                    print("🔎 Showing free slots...")
                elif parts[1] == "--mine":
                    print("📋 Showing your bookings...")
                else:
                    print("❌ Unknown view option.")
            else:
                print("❌ Please specify view option --free or --mine.")
        elif cmd == "cancel" and "--slot-id" in parts:
            idx = parts.index("--slot-id") + 1
            if idx < len(parts):
                slot_id = parts[idx]
                print(f"❌ Cancelling booking for slot ID {slot_id}...")
            else:
                print("❌ Please specify a slot ID after --slot-id.")
        else:
            print("❌ Unknown command.")

    elif role == "volunteer":
        if cmd == "volunteer" and "--slot-id" in parts:
            idx = parts.index("--slot-id") + 1
            if idx < len(parts):
                slot_id = parts[idx]
                print(f"🙋 Signing up to volunteer for slot ID {slot_id}...")
            else:
                print("❌ Please specify a slot ID after --slot-id.")
        elif cmd == "view":
            if len(parts) > 1:
                if parts[1] == "--all":
                    print("🔎 Showing all slots...")
                elif parts[1] == "--mine":
                    print("📋 Showing your volunteer slots...")
                else:
                    print("❌ Unknown view option.")
            else:
                print("❌ Please specify view option --all or --mine.")
        elif cmd == "cancel" and "--slot-id" in parts:
            idx = parts.index("--slot-id") + 1
            if idx < len(parts):
                slot_id = parts[idx]
                print(f"❌ Cancelling volunteer slot ID {slot_id}...")
            else:
                print("❌ Please specify a slot ID after --slot-id.")
        else:
            print("❌ Unknown command.")
    else:
        print("❌ Unknown role or command.")

    return True  # Continue menu loop

def run():
    session = load_session()
    if not session or not session.get("logged_in"):
        print("❌ Not logged in. Please login first.")
        return

    role = session.get("role")

    while True:
        show_menu(role)
        command = input("Enter command: ")
        if not handle_command(role, command):
            break

if __name__ == "__main__":
    run()
