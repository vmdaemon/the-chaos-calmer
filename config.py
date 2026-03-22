"""
TheChaosCalmer — Configuration
Edit this file to personalise the agent for your family.
"""

# ── Family ────────────────────────────────────────────────────────────────────

FAMILY_NAME = "VM & RM family"

PARENTS = [
    {"name": "VM", "email": "vardhan.ei@gmail.com"},
    {"name": "RM", "email": "vardhan.ei@gmail.com"},
]

KIDS = [
    {"name": "Son", "age": 6, "school": "Elementary School"},
    {"name": "Daughter", "age": 3, "school": "Preschool"},
]

# ── Email accounts ────────────────────────────────────────────────────────────

# The Outlook email that receives school notifications
# This will be monitored via IMAP (Outlook supports IMAP)
# Kept for backwards compatibility (historically Outlook IMAP).
# If you forward school emails into Gmail, this can stay as the original inbox.
SCHOOL_EMAIL_ACCOUNT = "mramya9@outlook.com"

# Gmail account used to SEND the morning briefing to parents
GMAIL_SENDER_ACCOUNT = "vardhan.ei@gmail.com"


# Gmail will search for emails from these senders or with these subjects
# Leave empty to scan the entire inbox.
SCHOOL_EMAIL_SENDERS = []

SCHOOL_EMAIL_KEYWORDS = [
    "picture day",
    "field trip",
    "early dismissal",
    "school closed",
    "permission slip",
    "dress up",
    "show and tell",
    "parent night",
    "report card",
    "conference",
    "holiday",
    "no school",
    "fundraiser",
    "pajama day",
    "spirit week",
    "lunch menu",
    "school supply",
    "vaccination",
    "health form",
    "emergency contact",
]

# ── Pickup rules ──────────────────────────────────────────────────────────────

# Default weekly pickup schedule — override per-day as needed
# "Dad", "Mum", or "Shared" (means check calendars to decide)
DEFAULT_PICKUP_SCHEDULE = {
    "Monday": "Dad",
    "Tuesday": "Mum",
    "Wednesday": "Dad",
    "Thursday": "Dad",
    "Friday": "Mum",
}

PICKUP_TIME = "2:45 PM"  # school dismissal time (ET)
PRESCHOOL_PICKUP_TIME = "5:30 PM"  # daycare/preschool closing

# If both parents have a meeting within this window, flag as a conflict
PICKUP_CONFLICT_WINDOW_MINUTES = 60

# ── Daily routines ────────────────────────────────────────────────────────────

MORNING_ROUTINE = [
    {"time": "6:30 AM", "task": "Wake up, kids get dressed"},
    {"time": "6:45 AM", "task": "Breakfast"},
    {"time": "7:15 AM", "task": "Pack bags, check school notes"},
    {"time": "7:30 AM", "task": "Leave for school / drop off"},
    {"time": "8:00 AM", "task": "Parents start work"},
]

AFTERNOON_ROUTINE = [
    {"time": "5:00 PM", "task": "Pickup reminder — who is driving today?"},
    {"time": "5:30 PM", "task": "Snack time for kids"},
    {"time": "6:00 PM", "task": "Dinner prep"},
    {"time": "6:30 PM", "task": "Dinner"},
]

BEDTIME_ROUTINE = [
    {"time": "7:00 PM", "task": "Bath time"},
    {"time": "7:30 PM", "task": "Pyjamas, brush teeth"},
    {"time": "7:45 PM", "task": "Bedtime story (age 3)"},
    {"time": "8:00 PM", "task": "Lights out age 3, reading for age 6"},
    {"time": "8:30 PM", "task": "Lights out age 6"},
]

# ── Notification schedule ─────────────────────────────────────────────────────

MORNING_BRIEFING_TIME = "06:45"  # cron: runs at this time Mon–Fri
AFTERNOON_NUDGE_TIME = "17:00"  # 5pm pickup reminder
BEDTIME_NUDGE_TIME = "18:30"  # 6:30pm bedtime wind-down

# ── Gemini model ─────────────────────────────────────────────────────────────

GEMINI_MODEL = "gemini-2.5-flash-lite"  # Free tier — 15 RPM, 1M tokens/day
