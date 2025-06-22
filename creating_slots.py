from datetime import datetime, timedelta
from slot_management import load_slots, save_slots
from calendar_sync import get_calendar_service

def create_slot(volunteer_email, start_time, duration=60):
    """Create a new volunteer slot and sync with Google Calendar"""
    slots = load_slots()
    service = get_calendar_service()

    try:
        start = datetime.fromisoformat(start_time)
    except ValueError:
        return "❌ Invalid start time format. Use ISO format."

    end = start + timedelta(minutes=duration)

    event = {
        'summary': 'Code Clinic Session',
        'description': f'Volunteer: {volunteer_email}',
        'start': {'dateTime': start.isoformat(), 'timeZone': 'Africa/Johannesburg'},
        'end': {'dateTime': end.isoformat(), 'timeZone': 'Africa/Johannesburg'},
    }

    try:
        created_event = service.events().insert(
            calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
            body=event
        ).execute()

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
