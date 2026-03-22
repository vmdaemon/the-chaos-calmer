"""
Routines Module — builds today's routine briefing,
handles school days vs weekends, public holidays.
"""

from datetime import date
from config import MORNING_ROUTINE, AFTERNOON_ROUTINE, BEDTIME_ROUTINE, KIDS

# US public holidays (add your own)
PUBLIC_HOLIDAYS = [
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25",
    "2026-07-04", "2026-09-07", "2026-11-26", "2026-12-25",
]

def is_school_day(today: date) -> bool:
    if today.weekday() >= 5:  # Saturday or Sunday
        return False
    if today.strftime("%Y-%m-%d") in PUBLIC_HOLIDAYS:
        return False
    return True

def build_todays_routine(today: date, weekday: str) -> dict:
    school_day = is_school_day(today)

    if school_day:
        return {
            "type": "School day",
            "morning": MORNING_ROUTINE,
            "afternoon": AFTERNOON_ROUTINE,
            "bedtime": BEDTIME_ROUTINE,
            "notes": f"School day — {KIDS[0]['name']} and {KIDS[1]['name']} both need to be ready by 7:30am.",
        }
    else:
        day_type = "Weekend" if today.weekday() >= 5 else "Public holiday"
        return {
            "type": day_type,
            "morning": [
                {"time": "7:30 AM", "task": "Relaxed wake up"},
                {"time": "8:30 AM", "task": "Breakfast"},
            ],
            "afternoon": [
                {"time": "12:00 PM", "task": "Lunch"},
                {"time": "2:00 PM",  "task": "Nap / quiet time for the 3 year old"},
            ],
            "bedtime": BEDTIME_ROUTINE,
            "notes": f"{day_type} — no school run needed. Enjoy the slower morning!",
        }
