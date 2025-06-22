import json
import os
from datetime import datetime, timedelta
from calendar_sync import *
from email_utils import *
from calendar_sync import *

def merge_slots(local_slots, remote_slots):
    """Merge local and Google Calendar slots intelligently."""
    merged = {slot["id"]: slot for slot in local_slots}

    for event in remote_slots:
        slot_id = event['id']
        if slot_id not in merged:
            merged[slot_id] = {
                "id": slot_id,
                "volunteer": event['description'].split("Volunteer: ")[-1].split("\n")[0],
                "start": event['start']['dateTime'],
                "end": event['end']['dateTime'],
                "booked_by": "Student: " in event['description'] and event['description'].split("Student: ")[-1] or None,
                "status": "booked" if "Student: " in event['description'] else "available"
            }
    return list(merged.values())

def fetch_all_slots_from_calendar():
    service = get_calendar_service()
    events_result = service.events().list(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
        maxResults=50,
        singleEvents=True,
        orderBy='startTime',
        q='Code Clinic Session'  # Filter by title
    ).execute()

    events = events_result.get('items', [])
    slots = []

    for event in events:
        start = event['start'].get('dateTime')
        end = event['end'].get('dateTime')
        description = event.get('description', '')
        volunteer = description.split('Volunteer: ')[-1].split('\n')[0].strip() if 'Volunteer:' in description else 'Unknown'
        booked_by = ''

        if 'Student:' in description:
            booked_by = description.split('Student: ')[-1].strip()

        slot = {
            "id": event["id"],
            "volunteer": volunteer,
            "start": start,
            "end": end,
            "booked_by": booked_by if booked_by else None,
            "status": "booked" if booked_by else "available"
        }
        slots.append(slot)

    return slots

SLOTS_FILE = "data/slots.json"

def load_slots():
    if not os.path.exists(SLOTS_FILE):
        return []
    with open(SLOTS_FILE, "r") as f:
        return json.load(f)

def save_slots(slots):
    with open(SLOTS_FILE, "w") as f:
        json.dump(slots, f, indent=2)

PERSONAL_EVENTS_FILE = "data/personal_events.json"

def load_personal_events():
    if not os.path.exists(PERSONAL_EVENTS_FILE):
        return []
    with open(PERSONAL_EVENTS_FILE, "r") as f:
        return json.load(f)

def save_all_personal_events(events):
    """Overwrite the file with the given list of personal events."""
    with open(PERSONAL_EVENTS_FILE, "w") as f:
        json.dump(events, f, indent=2)

def save_personal_event(event):
    """Append a new personal event to the list."""
    events = load_personal_events()
    events.append(event)
    save_all_personal_events(events)

def remove_personal_event(email, slot_start, event_type):
    """Remove an event by email, start time, and type. Also remove from Google Calendar if ID saved."""
    events = load_personal_events()
    service = get_calendar_service()
    updated_events = []

    for e in events:
        if e.get("email") == email and e.get("start") == slot_start and e.get("type") == event_type:
            # Try to delete from Google Calendar
            try:
                if e.get("google_event_id"):
                    service.events().delete(calendarId="primary", eventId=e["google_event_id"]).execute()
                    print(f"🗑️ Deleted personal Google event: {e['google_event_id']}")
            except Exception as ex:
                print(f"⚠️ Could not delete personal event from Google Calendar: {ex}")
        else:
            updated_events.append(e)

    save_all_personal_events(updated_events)

def create_slot(volunteer_email, start_time, duration=60):
    """Create a new volunteer slot and sync with Google Calendar"""
    slots = load_slots()
    service = get_calendar_service()

    # Convert to datetime objects
    start = datetime.fromisoformat(start_time)
    end = start + timedelta(minutes=duration)

    # Create calendar event
    event = {
        'summary': 'Code Clinic Session',
        'description': f'Volunteer: {volunteer_email}',
        'start': {'dateTime': start.isoformat(), 'timeZone': 'Africa/Johannesburg'},
        'end': {'dateTime': end.isoformat(), 'timeZone': 'Africa/Johannesburg'},
    }

    # Also add to volunteer’s personal calendar
    personal_event = {
        'summary': 'Code Clinic Session (You are hosting)',
        'description': f'Volunteer: {volunteer_email}',
        'start': {
            'dateTime': start.isoformat(),
            'timeZone': 'Africa/Johannesburg',
        },
        'end': {
            'dateTime': end.isoformat(),
            'timeZone': 'Africa/Johannesburg',
        }
    }
    try:
        service.events().insert(calendarId='primary', body=personal_event).execute()
        print("📅 Slot added to your personal calendar.")
    except Exception as e:
        print(f"⚠️ Could not add to personal calendar: {e}")

    try:
        created_event = service.events().insert(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            body=event
        ).execute()

        # Add to local slots database
        new_slot = {
            "id": created_event['id'],
            "volunteer": volunteer_email,
            "start": start_time,
            "end": end.isoformat(),
            "booked_by": None,
            "status": "available"
        }

        slots.append(new_slot)
        save_slots(slots)
        return f"✅ Slot created successfully (ID: {created_event['id']})"
    except Exception as e:
        return f"❌ Error creating slot: {str(e)}"

def book_slot(slot_id, student_email):
    slots = load_slots()
    service = get_calendar_service()
    slot = next((s for s in slots if s["id"] == slot_id), None)

    if not slot:
        return "❌ Slot not found"
    if slot["booked_by"]:
        return "❌ Slot already booked"

    personal_event = {
        'summary': 'Code Clinic Session (You booked)',
        'description': f'Mentor: {slot["volunteer"]}\nBooked by: {student_email}',
        'start': {'dateTime': slot["start"], 'timeZone': 'Africa/Johannesburg'},
        'end': {'dateTime': slot["end"], 'timeZone': 'Africa/Johannesburg'}
    }

    try:
        personal_created = service.events().insert(calendarId="primary", body=personal_event).execute()
        save_personal_event({
            "email": student_email,
            "type": "booked",
            "start": slot["start"],
            "end": slot["end"],
            "google_event_id": personal_created["id"]
        })
        print("📅 Added booking to personal calendar.")
    except Exception as e:
        print(f"⚠️ Personal calendar add failed: {e}")

    try:
        event = service.events().get(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            eventId=slot_id
        ).execute()
        event["summary"] = f'Code Clinic Session (Booked by {student_email})'
        event["description"] = f'Volunteer: {slot["volunteer"]}\nStudent: {student_email}'
        service.events().update(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            eventId=slot_id,
            body=event
        ).execute()

        slot["booked_by"] = student_email
        slot["status"] = "booked"
        save_slots(slots)
        return "✅ Slot booked"
    except Exception as e:
        return f"❌ Booking error: {e}"

def cancel_slot(slot_id, user_email):
    slots = load_slots()
    service = get_calendar_service()
    slot = next((s for s in slots if s["id"] == slot_id), None)

    if not slot:
        return "❌ Slot not found"
    if slot["volunteer"] != user_email and slot["booked_by"] != user_email:
        return "❌ No permission to cancel this slot"

    try:
        if slot["volunteer"] == user_email:
            service.events().delete(
                calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
                eventId=slot_id
            ).execute()
            remove_personal_event(user_email, slot["start"], "hosted")
            slots = [s for s in slots if s["id"] != slot_id]
            save_slots(slots)
            return "✅ Slot deleted"

        else:
            event = service.events().get(
                calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
                eventId=slot_id
            ).execute()
            event["summary"] = "Code Clinic Session"
            event["description"] = f'Volunteer: {slot["volunteer"]}'
            service.events().update(
                calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
                eventId=slot_id,
                body=event
            ).execute()
            remove_personal_event(user_email, slot["start"], "booked")
            slot["booked_by"] = None
            slot["status"] = "available"
            save_slots(slots)
            return "✅ Booking canceled"
    except Exception as e:
        return f"❌ Cancel error: {e}"


def view_slots(filter_type, user_email=None, source="local"):
    """View slots from either local or Google source"""
    try:
        if source == "google":
            if filter_type == "free":
                return fetch_open_google_slots()
            if filter_type == "mine":
                return fetch_my_google_slots(user_email)
            if filter_type == "all":
                return fetch_all_slots_from_calendar()
            else:
                print("🔧 Only 'free' slot viewing is supported from Google Calendar.")
                return []
        else:  # Default local
            slots = load_slots()

        if filter_type == "free":
            return [s for s in slots if s["status"] == "available"]
        elif filter_type == "mine":
            if not user_email:
                return []
            return [s for s in slots if s["volunteer"] == user_email or s["booked_by"] == user_email]
        elif filter_type == "all":
            return slots
        else:
            return []

    except Exception as e:
        print(f"⚠️ Error fetching slots: {e}")
        return []

def sync_slots(direction):
    if direction == "pull":
        sync_pull_to_local()
    elif direction == "push":
        sync_push_to_google()
    else:
        print("❌ Unknown sync direction. Use 'pull' or 'push'.")


def sync_offline_bookings():
    slots = load_slots()
    service = get_calendar_service()
    synced = []

    for slot in slots:
        if slot.get("sync_pending"):
            try:
                event = service.events().get(calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com', eventId=slot["id"]).execute()
                if event['description'].find("Student: ") != -1:
                    print(f"❌ Cannot sync slot {slot['id']}: Already booked.")
                    send_email(slot["booked_by"], "Booking Failed", f"Slot {slot['start']} was already taken.")
                    slot["booked_by"] = None
                    slot["status"] = "available"
                else:
                    event['summary'] = f'Code Clinic Session (Booked by {slot["booked_by"]})'
                    event['description'] += f'\nStudent: {slot["booked_by"]}'
                    service.events().update(calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com', eventId=slot["id"], body=event).execute()
                    send_email(slot["booked_by"], "Booking Confirmed", f"Your slot at {slot['start']} is confirmed.")
                slot.pop("sync_pending", None)
                synced.append(slot)
            except Exception as e:
                print(f"❌ Sync failed for {slot['id']}: {str(e)}")

    save_slots(slots)
    return f"🔄 Synced {len(synced)} bookings"


def sync_pull_to_local():
    """Pull open slots from Google Calendar and store them locally"""
    slots = fetch_all_slots_from_calendar()
    # for slot in slots:
    #     slot["id"] = str(uuid.uuid4())  # Give unique local ID

    with open("data/slots.json", "w") as f:
        json.dump(slots, f, indent=4)

    print(f"✅ Pulled {len(slots)} slots from Google Calendar to local slots.json.")
