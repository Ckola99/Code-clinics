import sys
import time
from login import *
from slot_management import *

def initialize_data_files():
    """Ensure all required data files exist with proper structure"""
    if not os.path.exists("users.json"):
        with open("users.json", "w") as f:
            json.dump([], f)

    if not os.path.exists("session.json"):
        with open("session.json", "w") as f:
            json.dump({}, f)

    if not os.path.exists("data/slots.json"):
        with open("data/slots.json", "w") as f:
            json.dump([], f)

# Update the show_role_menu function to include command processing
def process_command(role, command_parts, session):
    try:
        if role == "student":
            source = "local"
            if "--source" in command_parts:
                src_index = command_parts.index("--source") + 1
                if src_index < len(command_parts):
                    source = command_parts[src_index]

            if command_parts[0] == "book" and "--slot-id" in command_parts:
                slot_id_index = command_parts.index("--slot-id") + 1
                slot_id = command_parts[slot_id_index]
                result = book_slot(slot_id, session["email"])
                print(result)
            elif command_parts[0] == "view" and "--free" in command_parts:
                slots = view_slots("free")
                display_slots(slots, "Available Slots")
            elif command_parts[0] == "view" and "--mine" in command_parts:
                slots = view_slots("mine", session["email"])
                display_slots(slots, "Your Bookings")
            elif command_parts[0] == "view" and "--all" in command_parts:
                slots = view_slots("all", source="google")
                display_slots(slots, "All Slots (Google Calendar)")
            elif command_parts[0] == "cancel" and "--slot-id" in command_parts:
                slot_id_index = command_parts.index("--slot-id") + 1
                slot_id = command_parts[slot_id_index]
                result = cancel_slot(slot_id, session["email"])
                print(result)
            elif command_parts[0] == "logout":
                return False
            else:
                print("❌ Invalid command")

        elif role == "volunteer":
            source = "local"
            if "--source" in command_parts:
                src_index = command_parts.index("--source") + 1
                if src_index < len(command_parts):
                    source = command_parts[src_index]


            if command_parts[0] == "volunteer" and "--datetime" in command_parts:
                slots = load_slots()

                try:
                    dt_index = command_parts.index("--datetime") + 1
                    datetime_str = command_parts[dt_index]
                    result = create_slot(session["email"], datetime_str)
                    print(result)
                except Exception as e:
                    print(f"❌ Failed to create slot: {str(e)}")
                    print("Please use: volunteer --datetime 'YYYY-MM-DDTHH:MM:SS' eg: 2025-06-05T12:00:00")

            elif command_parts[0] == "view":
                if "--free" in command_parts:
                    slots = view_slots("free", user_email=session["email"], source=source)
                    display_slots(slots, f"Available Slots ({source.upper()})")
                elif "--mine" in command_parts:
                    slots = view_slots("mine", session["email"], source=source)
                    display_slots(slots, f"Your Bookings ({source.upper()})")
                elif "--all" in command_parts:
                    slots = view_slots("all", source=source)
                    display_slots(slots, f"All Slots ({source.upper()})")
                else:
                    print("❌ Invalid view option")
            elif command_parts[0] == "cancel" and "--slot-id" in command_parts:
                slot_id_index = command_parts.index("--slot-id") + 1
                slot_id = command_parts[slot_id_index]
                result = cancel_slot(slot_id, session["email"])
                print(result)
            elif command_parts[0] == "sync":
                if "--pull" in command_parts:
                    sync_slots("pull")
                    print(session['email'])
                elif "--push" in command_parts:
                    
                    sync_slots("push")
                else:
                    print("❌ Use: sync --pull or sync --push")
            elif command_parts[0] == "logout":
                return False
            else:
                print("❌ Invalid command")
        return True
    except IndexError:
        print("❌ Invalid command format")
        return True

def display_slots(slots, title):
    print(f"\n📅 {title}")
    if not slots:
        print("No slots found")
        return

    for slot in slots:
        status = "🟢 FREE" if slot["status"] == "available" else "🔴 BOOKED"
        booked_by = f"by {slot['booked_by']}" if slot["booked_by"] else ""
        print(f"""
ID: {slot['id']}
⏰ Time: {slot['start']} to {slot['end']}
🧑‍🏫 Volunteer: {slot['volunteer']}
{status} {booked_by}
------------------------------------""")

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
🔹 book --slot-id <id>                      Book a Code Clinic slot
🔹 view --free [--source local|google]      View available slots
🔹 view --mine [--source local]             View your bookings
🔹 view --all [--source local]              View all slots
🔁 sync --pull                              Backup Google Calendar slots → local file
🔁 sync --push                              Upload local slots → Google Calendar
🔹 cancel --slot-id <id>                    Cancel your booking
🔹 logout                                   Log out
""")
    elif role == "volunteer":
        print("""
🔹 volunteer --datetime YYYY-MM-DDTHH:MM:SS                Sign up to volunteer
🔹 view --free [--source local|google]      View available slots
🔹 view --mine [--source local]             View your bookings
🔹 view --all [--source local]              View all slots
🔁 sync --pull                              Backup Google Calendar slots → local file
🔁 sync --push                              Upload local slots → Google Calendar
🔹 cancel --slot-id <id>                    Cancel your volunteer slot
🔹 logout                                   Log out
""")
    else:
        print("❌ Unknown role.")

def main():

    initialize_data_files()

    if '--exit' in sys.argv:
        print("👋 Exiting. Goodbye!")
        sys.exit()

    # Improved argument parsing
    try:
        args = sys.argv[1:]
        email = None
        password = None

        # Parsing the arguments more robustly
        for i, arg in enumerate(args):
            if arg == '--login' and i+1 < len(args):
                email = args[i+1]
            elif arg == '--password' and i+1 < len(args):
                password = args[i+1]

        if email is not None and password is not None:
            users = load_users()
            existing_user = next((u for u in users if u["email"] == email), None)

            if not existing_user:
                print("🔐 Creating new account...")
                role = prompt_role()
                if not role:
                    print("❌ Invalid role. Exiting.")
                    return
                new_user = {"email": email, "password": password, "role": role}
                users.append(new_user)
                save_users(users)
                save_session(new_user)
                print(f"✅ Account created and logged in as {role}.")
                show_role_menu(role)

                session = load_session()

                while True:
                    command = input("\nEnter command: ").strip()
                    if not command:
                        continue
                    if command.lower() == "logout":
                        print("👋 Logging out...")
                        break
                    command_parts = command.split()
                    if not process_command(session["role"], command_parts, session):
                        break
            else:
                login_msg = login_user(email, password)
                print(login_msg)
                if "successful" in login_msg:
                    session = load_session()
                    show_role_menu(session["role"])

                    while True:
                        command = input("\nEnter command: ").strip()
                        if not command:
                            continue

                        if command.lower() == "logout":
                            print("👋 Logging out...")
                            break

                        command_parts = command.split()
                        if not process_command(session["role"], command_parts, session):
                            break
        else:
            print("❌ Please provide both --login and --password with values")
            guide_user()
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")
        guide_user()

if __name__ == "__main__":
    main()
