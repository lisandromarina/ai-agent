import os
from dotenv import load_dotenv
from fastapi import Request
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from datetime import datetime, timedelta
import pytz
from agent.agent import BookingDetails
from google.auth.transport.requests import Request as GoogleRequest

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/calendar']
TIMEZONE = "America/Montreal"


# ------------------- AUTH & SERVICE -------------------

def get_creds():
    flow = InstalledAppFlow.from_client_config({
        "installed": {
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost:8080/"]
        }
    }, SCOPES)
    return flow.run_local_server(port=8080)


def get_calendar_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(GoogleRequest())
        else:
            creds = get_creds()

        with open('token.json', 'w') as token_file:
            token_file.write(creds.to_json())

    return build('calendar', 'v3', credentials=creds)


# ------------------- HELPERS -------------------

def make_timezone_aware(dt: datetime):
    tz = pytz.timezone(TIMEZONE)
    if dt.tzinfo is None:
        return tz.localize(dt)
    return dt.astimezone(tz)


def get_events_between(start_dt: datetime, end_dt: datetime):
    service = get_calendar_service()
    events_result = service.events().list(
        calendarId='primary',
        timeMin=start_dt.isoformat(),
        timeMax=end_dt.isoformat(),
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    return events_result.get("items", [])


# ------------------- REQUIREMENTS -------------------

def check_and_book(booking_details: BookingDetails):
    if check_availability(booking_details):
        print("Making booking...")
        return book_event(booking_details)
    print("Not available")
    return None


def suggest_free_spots_day(date: datetime, slot_minutes: int = 30):
    start_of_day = make_timezone_aware(datetime(date.year, date.month, date.day, 0, 0))
    end_of_day = start_of_day + timedelta(days=1)

    free_slots = []
    current_start = start_of_day

    while current_start + timedelta(minutes=slot_minutes) <= end_of_day:
        if not get_events_between(current_start, current_start + timedelta(minutes=slot_minutes)):
            free_slots.append(current_start)
        current_start += timedelta(minutes=slot_minutes)

    return free_slots


def suggest_free_spots_for_given_day(date: datetime, slot_minutes: int = 30):
    return suggest_free_spots_day(date, slot_minutes)


def suggest_free_spots_week(start_date: datetime, slot_minutes: int = 30):
    free_slots = {}
    for i in range(7):
        day = start_date + timedelta(days=i)
        free_slots[day.date()] = suggest_free_spots_day(day, slot_minutes)
    return free_slots


def next_free_slots(count: int = 5, slot_minutes: int = 30):
    now = make_timezone_aware(datetime.now())
    end_check = now + timedelta(days=30)
    slots = []

    current_start = now
    while current_start < end_check and len(slots) < count:
        if not get_events_between(current_start, current_start + timedelta(minutes=slot_minutes)):
            slots.append(current_start)
        current_start += timedelta(minutes=slot_minutes)

    return slots


def has_upcoming_reservation():
    now = make_timezone_aware(datetime.now())
    future_events = get_events_between(now, now + timedelta(days=30))
    return len(future_events) > 0, future_events


def cancel_reservation(event_id: str):
    service = get_calendar_service()
    service.events().delete(calendarId='primary', eventId=event_id).execute()
    return True


# ------------------- EXISTING -------------------

def check_availability(booking_details: BookingDetails):
    # Ensure booking_datetime is a datetime object
    if isinstance(booking_details.booking_datetime, str):
        start_dt = make_timezone_aware(datetime.fromisoformat(booking_details.booking_datetime))
    else:
        start_dt = make_timezone_aware(booking_details.booking_datetime)

    end_dt = start_dt + timedelta(minutes=booking_details.duration_minutes)
    return len(get_events_between(start_dt, end_dt)) == 0


def book_event(booking_details: BookingDetails):
    # Ensure booking_datetime is a datetime object
    if isinstance(booking_details.booking_datetime, str):
        start_dt = make_timezone_aware(datetime.fromisoformat(booking_details.booking_datetime))
    else:
        start_dt = make_timezone_aware(booking_details.booking_datetime)

    end_dt = start_dt + timedelta(minutes=booking_details.duration_minutes)

    event = {
        "summary": booking_details.service,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": TIMEZONE},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": TIMEZONE}
    }

    service = get_calendar_service()
    created_event = service.events().insert(calendarId='primary', body=event).execute()
    return created_event.get("htmlLink")
