"""
TheChaosCalmer — School Email Reader
Reads school emails from Gmail (forwarded from Outlook).
Uses Google Gmail API — same credentials as Calendar, no extra setup.
"""

import os
import json
import base64
import google.generativeai as genai
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config import SCHOOL_EMAIL_SENDERS, SCHOOL_EMAIL_KEYWORDS, KIDS, GEMINI_MODEL


def get_gmail_service():
    """Build Gmail API service using existing Google credentials."""
    creds_data = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
    token_data = json.loads(os.environ["GOOGLE_TOKEN_JSON"])

    creds = Credentials(
        token=token_data.get("token"),
        refresh_token=token_data.get("refresh_token"),
        token_uri=creds_data["installed"]["token_uri"],
        client_id=creds_data["installed"]["client_id"],
        client_secret=creds_data["installed"]["client_secret"],
        scopes=[
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.send",
            "https://www.googleapis.com/auth/calendar",
        ],
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("gmail", "v1", credentials=creds)


def build_search_query() -> str:
    """Build Gmail search query for school emails from last 7 days."""
    since = (datetime.now() - timedelta(days=7)).strftime("%Y/%m/%d")
    sender_parts  = " OR ".join(f"from:{s}" for s in SCHOOL_EMAIL_SENDERS)
    subject_parts = " OR ".join(
        f'subject:"{k}"' for k in SCHOOL_EMAIL_KEYWORDS[:8]
    )
    return f"({sender_parts} OR {subject_parts}) after:{since}"


def get_email_body(service, msg_id: str) -> str:
    """Extract subject, sender, date and plain text body from a Gmail message."""
    msg = service.users().messages().get(
        userId="me", id=msg_id, format="full"
    ).execute()

    payload = msg.get("payload", {})
    headers = {h["name"]: h["value"] for h in payload.get("headers", [])}
    subject  = headers.get("Subject", "No subject")
    sender   = headers.get("From", "Unknown")
    date_str = headers.get("Date", "")

    def extract_text(parts):
        for part in parts:
            if part.get("mimeType") == "text/plain":
                data = part.get("body", {}).get("data", "")
                if data:
                    return base64.urlsafe_b64decode(data).decode(
                        "utf-8", errors="ignore"
                    )
            if "parts" in part:
                result = extract_text(part["parts"])
                if result:
                    return result
        return ""

    body = ""
    if "parts" in payload:
        body = extract_text(payload["parts"])
    elif payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")

    return (
        f"FROM: {sender}\nDATE: {date_str}\n"
        f"SUBJECT: {subject}\n\n{body[:1500]}"
    )


def parse_school_alerts(emails_text: str) -> list[dict]:
    """Use Gemini to extract structured school alerts from email text."""
    if not emails_text.strip():
        return []

    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    model    = genai.GenerativeModel(GEMINI_MODEL)
    kids_info = ", ".join(
        f"{k['name']} (age {k['age']}, {k['school']})" for k in KIDS
    )

    prompt = f"""You are a school notification parser for a family with kids: {kids_info}.

Parse these school emails and extract important information.

EMAILS:
{emails_text}

Return ONLY a JSON array. No markdown fences. Format:
[
  {{
    "title": "Short event/alert title",
    "description": "What parents need to know (1-2 sentences)",
    "date": "YYYY-MM-DD if a specific date is mentioned, else null",
    "time": "HH:MM if mentioned, else null",
    "action_required": true or false,
    "action": "What parent needs to DO e.g. sign form, send money",
    "urgent": true or false,
    "kid": "Child name this applies to, or Both",
    "has_date": true or false
  }}
]

Only include genuinely important items. Return [] if nothing important.
Mark urgent=true only for things needing action TODAY or tomorrow."""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"  Gemini parse error: {e}")
        return []


def get_school_alerts() -> list[dict]:
    """Main entry — fetch from Gmail, parse with Gemini."""
    try:
        service = get_gmail_service()
        query   = build_search_query()
        results = service.users().messages().list(
            userId="me", q=query, maxResults=20
        ).execute()

        messages = results.get("messages", [])
        if not messages:
            print("  No school emails found in Gmail")
            return []

        emails_text = ""
        for msg in messages[:10]:
            body = get_email_body(service, msg["id"])
            emails_text += f"\n\n--- EMAIL ---\n{body}"

        print(f"  Found {len(messages)} school-related emails in Gmail")
        return parse_school_alerts(emails_text)

    except Exception as e:
        print(f"  Gmail read error: {e}")
        return []
