"""
TheChaosCalmer — Main Orchestrator
Runs 3x daily via GitHub Actions. Uses Gemini AI + Outlook + Google Calendar.
"""

import os
import json
import sys
from datetime import datetime, date
import google.generativeai as genai
import gmail_module
import calendar_module
import routines_module
import notifications
from config import PARENTS, KIDS, GEMINI_MODEL


def get_gemini():
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    return genai.GenerativeModel(GEMINI_MODEL)


def run_morning_briefing():
    print("=" * 60)
    print(f"TheChaosCalmer — {datetime.now().strftime('%A, %B %d %Y %H:%M')}")
    print("=" * 60)

    today   = date.today()
    weekday = today.strftime("%A")
    model   = get_gemini()

    # ── Module 1: School notifications ───────────────────────────────────────
    print("\n[1/3] Scanning school emails from Outlook...")
    school_alerts = gmail_module.get_school_alerts()
    print(f"  Found {len(school_alerts)} school alerts")

    cal_service = calendar_module.get_service()
    for alert in school_alerts:
        if alert.get("has_date"):
            calendar_module.add_school_event(cal_service, alert)
            print(f"  Added to calendar: {alert['title']}")

    # ── Module 2: Family sync ─────────────────────────────────────────────────
    print("\n[2/3] Checking family calendar conflicts...")
    dad_events = calendar_module.get_todays_events(cal_service, PARENTS[0]["email"])
    mum_events = calendar_module.get_todays_events(cal_service, PARENTS[1]["email"])
    pickup_owner, conflicts = calendar_module.resolve_pickup_owner(
        dad_events, mum_events, weekday
    )
    print(f"  Pickup owner today: {pickup_owner}")
    if conflicts:
        print(f"  Conflicts: {conflicts}")

    # ── Module 3: Routines ────────────────────────────────────────────────────
    print("\n[3/3] Building routine briefing...")
    todays_routine = routines_module.build_todays_routine(today, weekday)

    # ── Gemini: Compose morning briefing ─────────────────────────────────────
    print("\n Composing morning briefing with Gemini...")

    prompt = f"""You are a warm, helpful family assistant for a busy family.
Two working parents, kids aged {KIDS[0]['age']} and {KIDS[1]['age']}. No family support nearby.
Today is {weekday}, {today.strftime('%B %d, %Y')}.

SCHOOL ALERTS ({len(school_alerts)} items):
{json.dumps(school_alerts, indent=2) if school_alerts else "No new school alerts."}

FAMILY CALENDAR:
- {PARENTS[0]['name']}'s meetings today: {json.dumps(dad_events)}
- {PARENTS[1]['name']}'s meetings today: {json.dumps(mum_events)}
- Pickup owner: {pickup_owner}
- Conflicts: {json.dumps(conflicts) if conflicts else "None"}

TODAY'S ROUTINE TYPE: {todays_routine['type']}
NOTES: {todays_routine.get('notes', '')}

Write a warm, concise morning briefing. Sections:
1. Good morning (1 line, mention the day)
2. School alerts (only if any — list action items, flag urgent ones with ⚠️)
3. Today's ownership (who does pickup, any notes)
4. Quick day overview (key times only, bullet points, keep short)
5. One encouraging sentence to close

Keep it SHORT. Parents are rushed in the morning. Plain text only, no markdown."""

    response     = model.generate_content(prompt)
    briefing     = response.text.strip()
    subject      = f"Family briefing — {weekday} {today.strftime('%b %d')}"
    if conflicts:
        subject = f"⚠️ {subject} (schedule conflict!)"

    for parent in PARENTS:
        notifications.send_email(to=parent["email"], subject=subject, body=briefing)
        print(f"  Sent to {parent['name']} ({parent['email']})")

    print(f"\n Done! Morning briefing sent.")


def run_afternoon_nudge():
    print("Running afternoon pickup nudge...")
    model       = get_gemini()
    cal_service = calendar_module.get_service()
    today       = date.today()
    weekday     = today.strftime("%A")

    dad_events  = calendar_module.get_todays_events(cal_service, PARENTS[0]["email"])
    mum_events  = calendar_module.get_todays_events(cal_service, PARENTS[1]["email"])
    pickup_owner, conflicts = calendar_module.resolve_pickup_owner(
        dad_events, mum_events, weekday
    )

    if conflicts:
        body = f"PICKUP CONFLICT — both parents have meetings near pickup time.\n{chr(10).join(conflicts)}\n\nPlease coordinate immediately!"
    else:
        body = f"Pickup reminder: {pickup_owner} is doing pickup today. Have a great afternoon!"

    for parent in PARENTS:
        notifications.send_email(
            to=parent["email"],
            subject=f"Pickup reminder — {today.strftime('%b %d')}",
            body=body,
        )
    print("Afternoon nudge sent.")


def run_bedtime_nudge():
    print("Running bedtime nudge...")
    model = get_gemini()

    prompt = f"""Write a SHORT bedtime story starter (3 sentences max) for two kids aged {KIDS[0]['age']} and {KIDS[1]['age']}.
Magical, calming, ends on a sleepy note. Simple and age-appropriate. No title needed."""

    response      = model.generate_content(prompt)
    story_starter = response.text.strip()
    today         = date.today()

    body = f"""Time to start the bedtime routine!

  7:00 PM — Bath time
  7:30 PM — Pyjamas + brush teeth
  7:45 PM — Story time ({KIDS[1]['name']}, age {KIDS[1]['age']})
  8:00 PM — Lights out ({KIDS[1]['name']})
  8:00 PM — Reading time ({KIDS[0]['name']}, age {KIDS[0]['age']})
  8:30 PM — Lights out ({KIDS[0]['name']})

Tonight's story starter:
"{story_starter}"

You've got this — almost at the finish line!"""

    for parent in PARENTS:
        notifications.send_email(
            to=parent["email"],
            subject=f"Bedtime routine — {today.strftime('%b %d')}",
            body=body,
        )
    print("Bedtime nudge sent.")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "morning"
    if mode == "morning":
        run_morning_briefing()
    elif mode == "afternoon":
        run_afternoon_nudge()
    elif mode == "bedtime":
        run_bedtime_nudge()
    else:
        print(f"Unknown mode: {mode}. Use: morning | afternoon | bedtime")
