from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import os.path
import pickle
from datetime import datetime, timezone
import json
import uuid


# Define the scope: full access to your calendar
SCOPES = ['https://www.googleapis.com/auth/calendar']
CLIENT_SECRET_FILE = 'secrets/credentials.json'
TOKEN_PICKLE = 'token.pickle'


def get_calendar_service():
    """Authenticates the user and returns a Google Calendar API service"""
    creds = None

    # Load previously saved credentials if they exist
    if os.path.exists(TOKEN_PICKLE):
        with open(TOKEN_PICKLE, 'rb') as token:
            creds = pickle.load(token)

    # If no (valid) credentials, request login via browser
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open(TOKEN_PICKLE, 'wb') as token:
            pickle.dump(creds, token)

    service = build('calendar', 'v3', credentials=creds)
    return service


def list_upcoming_events():
    """Lists the next 10 upcoming events from the user's calendar"""
    service = get_calendar_service()

    print('Getting the upcoming 10 events...')
    events_result = service.events().list(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com', maxResults=10, singleEvents=True,
        orderBy='startTime').execute()
    events = events_result.get('items', [])

    if not events:
        print('No upcoming events found.')
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        print(start, event['summary'])

def create_calendar_event(service, event_details):
    """Create a new calendar event"""
    return service.events().insert(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
        body=event_details
    ).execute()

def update_calendar_event(service, event_id, updated_details):
    """Update an existing calendar event"""
    return service.events().update(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
        eventId=event_id,
        body=updated_details
    ).execute()

def delete_calendar_event(service, event_id):
    """Delete a calendar event"""
    return service.events().delete(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
        eventId=event_id
    ).execute()


def fetch_open_google_slots():
    """Fetches 'Code Clinic Session' events that are available (i.e. not booked)"""
    service = get_calendar_service()
    now = datetime.utcnow().isoformat() + 'Z'

    events_result = service.events().list(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',
        timeMin=now,
        maxResults=50,
        singleEvents=True,
        orderBy='startTime',
        q='Code Clinic Session'  # Search only these events
    ).execute()

    events = events_result.get('items', [])
    available_slots = []

    for event in events:
        if 'Booked by' in event.get('summary', ''):
            continue  # Skip booked events

        available_slots.append({
            "id": event['id'],
            "start": event['start'].get('dateTime', event['start'].get('date')),
            "end": event['end'].get('dateTime', event['end'].get('date')),
            "volunteer": event.get('description', 'Unknown').replace("Volunteer: ", ""),
            "booked_by": None,
            "status": "available"
        })

    return available_slots

def fetch_my_google_slots(user_email):
    service = get_calendar_service()
    now = datetime.utcnow().isoformat() + 'Z'

    events_result = service.events().list(
        calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com',  # your Code Clinic calendar ID
        timeMin=now,
        maxResults=50,
        singleEvents=True,
        orderBy='startTime',
        q='Code Clinic Session'
    ).execute()

    events = events_result.get('items', [])
    my_slots = []

    for event in events:
        description = event.get('description', '')
        if f'Volunteer: {user_email}' in description or f'Student: {user_email}' in description:
            my_slots.append({
                "id": event['id'],
                "start": event['start'].get('dateTime', event['start'].get('date')),
                "end": event['end'].get('dateTime', event['end'].get('date')),
                "volunteer": description.split("Volunteer: ")[-1].split('\n')[0] if "Volunteer: " in description else "Unknown",
                "booked_by": description.split("Student: ")[-1] if "Student: " in description else None,
                "status": "booked" if "Student: " in description else "available"
            })

    return my_slots


def sync_push_to_google():
    """Push local slots to Google Calendar (creates new events)"""
    with open("data/slots.json", "r") as f:
        local_slots = json.load(f)

    service = get_calendar_service()
    created_count = 0

    for slot in local_slots:
        if slot.get("status") != "available":
            continue  # Only push available slots

        # Check if it already exists in calendar by summary/date?
        # For now, just create a new one
        event = {
            "summary": "Code Clinic Session",
            "description": f"Volunteer: {slot.get('volunteer', 'unknown')}",
            "start": {
                "dateTime": slot["start"],
                "timeZone": "Africa/Johannesburg"
            },
            "end": {
                "dateTime": slot["end"],
                "timeZone": "Africa/Johannesburg"
            }
        }

        try:
            service.events().insert(calendarId='c_bc982f774c61d08824e6b5a7c0fac39f982c393030bcd0ee4e0af5a878c22ff4@group.calendar.google.com', body=event).execute()
            created_count += 1
        except Exception as e:
            print(f"❌ Failed to push slot: {e}")

    print(f"✅ Pushed {created_count} local slots to Google Calendar.")


if __name__ == '__main__':
    list_upcoming_events()
