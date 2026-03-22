"""
TheChaosCalmer — Notifications
Sends emails via Gmail API.
"""

import os
import json
import base64
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build


def _get_service():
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


def send_email(to: str, subject: str, body: str):
    """Send a plain-text email via Gmail API."""
    try:
        service = _get_service()
        message = MIMEText(body)
        message["to"]      = to
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        service.users().messages().send(
            userId="me", body={"raw": raw}
        ).execute()
        print(f"  Email sent to {to}")
    except Exception as e:
        print(f"  Email send error to {to}: {e}")
