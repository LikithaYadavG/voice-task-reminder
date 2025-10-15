import datetime
import pyttsx3
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import os
import pickle

# ---------------- Google Calendar Setup ----------------
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_calendar_service():
    creds = None
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)
    service = build("calendar", "v3", credentials=creds)
    return service


# ---------------- Fetch Today's Events ----------------
def get_todays_events(service):
    now = datetime.datetime.utcnow().isoformat() + "Z"
    end_of_day = (
        datetime.datetime.utcnow() + datetime.timedelta(days=1)
    ).isoformat() + "Z"

    events_result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now,
            timeMax=end_of_day,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = events_result.get("items", [])
    return events


# ---------------- Desktop Voice Reminder ----------------
def voice_reminder(events):
    engine = pyttsx3.init()
    if not events:
        engine.say("You have no events today.")
    else:
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            engine.say(f"Reminder: {event['summary']} at {start}")
    engine.runAndWait()


# ---------------- Main ----------------
if __name__ == "__main__":
    service = get_calendar_service()
    events = get_todays_events(service)
    voice_reminder(events)
