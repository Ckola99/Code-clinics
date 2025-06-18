from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import os.path
import pickle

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
        calendarId='primary', maxResults=10, singleEvents=True,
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
        calendarId='primary',
        body=event_details
    ).execute()

def update_calendar_event(service, event_id, updated_details):
    """Update an existing calendar event"""
    return service.events().update(
        calendarId='primary',
        eventId=event_id,
        body=updated_details
    ).execute()

def delete_calendar_event(service, event_id):
    """Delete a calendar event"""
    return service.events().delete(
        calendarId='primary',
        eventId=event_id
    ).execute()

if __name__ == '__main__':
    list_upcoming_events()
