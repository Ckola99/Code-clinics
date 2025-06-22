import json
import os
from slot_management import load_slots, save_slots
from calendar_sync import get_calendar_service 

def booking_slot(booking):
    #checking if files exists, loading them, or start on an empty list
    file_path = 'data/booking.json'

    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            bookings = json.load(f)
    else:
        bookings = []

    bookings.append(booking)

    #saves updated bookings to file
    with open(file_path, 'w') as f:
        json.dump(bookings, f, indent=2)

        
def book_slot(slot_id, student_email):
    """Book an available slot"""
    slots = load_slots()
    service = get_calendar_service()

    slot = next((s for s in slots if s["id"] == slot_id), None)
    if not slot:
        return "❌ Slot not found"

    if slot["booked_by"]:
        return "❌ Slot already booked"

    try:
        # Update calendar event
        event = service.events().get(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            eventId=slot_id
        ).execute()

        event['summary'] = f'Code Clinic Session (Booked by {student_email})'
        event['description'] = f'Volunteer: {slot["volunteer"]}\nStudent: {student_email}'

        service.events().update(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            eventId=slot_id,
            body=event
        ).execute()

        # Update local slot
        slot["booked_by"] = student_email
        slot["status"] = "booked"
        save_slots(slots)
        return "✅ Slot booked successfully"

    except Exception as e:
        if "offline" in str(e).lower() or isinstance(e, (ConnectionError, TimeoutError)):
            # Offline mode fallback
            print("📴 Offline mode: saving booking locally")
            slot["booked_by"] = student_email
            slot["status"] = "booked"
            slot["sync_pending"] = True
            save_slots(slots)
            return "📦 Booking saved locally. Will sync when online."
        else:
            # Other errors
            return f"❌ Error booking slot: {str(e)}"

