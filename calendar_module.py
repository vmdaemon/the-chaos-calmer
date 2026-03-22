"""
Calendar Module — reads both parents' calendars, detects conflicts,
decides who owns pickup, and adds school events.
"""

import os
import json
from datetime import datetime, date, timedelta
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config import PARENTS, DEFAULT_PICKUP_SCHEDULE, PICKUP_TIME, PICKUP_CONFLICT_WINDOW_MINUTES


def get_service():
    creds_data = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
    token_data = json.loads(os.environ["GOOGLE_TOKEN_JSON"])

    creds = Credentials(
        token=token_data.get("token"),
        refresh_token=token_data.get("refresh_token"),
        token_uri=creds_data["installed"]["token_uri"],
        client_id=creds_data["installed"]["client_id"],
        client_secret=creds_data["installed"]["client_secret"],
        scopes=["https://www.googleapis.com/auth/calendar"],
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("calendar", "v3", credentials=creds)


def get_todays_events(service, calendar_id: str = "primary") -> list[dict]:
    """Get all events for today from a calendar."""
    today = date.today()
    time_min = datetime.combine(today, datetime.min.time()).isoformat() + "Z"
    time_max = datetime.combine(today, datetime.max.time()).isoformat() + "Z"

    try:
        result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy="startTime",
        ).execute()

        events = []
        for e in result.get("items", []):
            start = e.get("start", {})
            end   = e.get("end", {})
            events.append({
                "title": e.get("summary", "Untitled"),
                "start": start.get("dateTime", start.get("date", "")),
                "end":   end.get("dateTime",   end.get("date", "")),
                "all_day": "date" in start and "dateTime" not in start,
            })
        return events
    except Exception as ex:
        print(f"  Calendar fetch error for {calendar_id}: {ex}")
        return []


def is_busy_at_pickup(events: list[dict]) -> bool:
    """Check if a parent has a meeting that overlaps with pickup time."""
    try:
        today = date.today()
        pickup_hour, pickup_min = map(int, PICKUP_TIME.replace(" PM", "").split(":"))
        pickup_hour += 12  # convert to 24h
        pickup_dt = datetime.combine(today, datetime.min.time().replace(
            hour=pickup_hour, minute=pickup_min
        ))
        window_start = pickup_dt - timedelta(minutes=PICKUP_CONFLICT_WINDOW_MINUTES)
        window_end   = pickup_dt + timedelta(minutes=30)

        for event in events:
            if event.get("all_day"):
                continue
            try:
                start_str = event["start"].replace("Z", "+00:00")
                end_str   = event["end"].replace("Z", "+00:00")
                evt_start = datetime.fromisoformat(start_str).replace(tzinfo=None)
                evt_end   = datetime.fromisoformat(end_str).replace(tzinfo=None)
                if evt_start < window_end and evt_end > window_start:
                    return True
            except (ValueError, KeyError):
                continue
        return False
    except Exception:
        return False


def resolve_pickup_owner(dad_events, mum_events, weekday: str) -> tuple[str, list]:
    """
    Determine who does pickup today and flag conflicts.
    Returns (owner_name, list_of_conflicts)
    """
    default = DEFAULT_PICKUP_SCHEDULE.get(weekday, "Shared")
    dad_busy = is_busy_at_pickup(dad_events)
    mum_busy = is_busy_at_pickup(mum_events)
    conflicts = []

    if dad_busy and mum_busy:
        conflicts.append(
            f"BOTH parents have meetings near pickup time ({PICKUP_TIME}). Immediate action needed!"
        )
        owner = "CONFLICT — coordinate now"
    elif default == "Shared":
        if dad_busy and not mum_busy:
            owner = PARENTS[1]["name"]  # Mum covers
        elif mum_busy and not dad_busy:
            owner = PARENTS[0]["name"]  # Dad covers
        else:
            owner = f"{PARENTS[0]['name']} or {PARENTS[1]['name']} (no conflict — either works)"
    else:
        # Assigned day — check if the assigned parent is free
        assigned_idx = 0 if default == PARENTS[0]["name"] else 1
        backup_idx   = 1 - assigned_idx
        assigned_busy = dad_busy if assigned_idx == 0 else mum_busy

        if assigned_busy:
            owner = PARENTS[backup_idx]["name"]
            conflicts.append(
                f"{PARENTS[assigned_idx]['name']} has a conflict near {PICKUP_TIME} — "
                f"{PARENTS[backup_idx]['name']} covering pickup."
            )
        else:
            owner = PARENTS[assigned_idx]["name"]

    return owner, conflicts


def add_school_event(service, alert: dict):
    """Add a school event to the primary Google Calendar."""
    if not alert.get("has_date") or not alert.get("date"):
        return

    try:
        date_str = alert["date"]
        time_str = alert.get("time")

        if time_str:
            start = {"dateTime": f"{date_str}T{time_str}:00", "timeZone": "America/New_York"}
            end_dt = datetime.strptime(f"{date_str}T{time_str}:00", "%Y-%m-%dT%H:%M:%S")
            end_dt += timedelta(hours=1)
            end = {"dateTime": end_dt.isoformat(), "timeZone": "America/New_York"}
        else:
            next_day = (datetime.strptime(date_str, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
            start = {"date": date_str}
            end   = {"date": next_day}

        kid_label = alert.get("kid", "Kids")
        action = alert.get("action", "")
        desc = alert.get("description", "")
        if action:
            desc += f"\n\nAction needed: {action}"

        body = {
            "summary": f"[School] {alert['title']} — {kid_label}",
            "description": desc,
            "start": start,
            "end":   end,
            "colorId": "11" if alert.get("urgent") else "1",
            "reminders": {
                "useDefault": False,
                "overrides": [
                    {"method": "popup", "minutes": 1440},
                    {"method": "email",  "minutes": 1440},
                ],
            },
        }
        service.events().insert(calendarId="primary", body=body).execute()
    except Exception as e:
        print(f"  Could not add school event: {e}")
