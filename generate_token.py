"""
Run this once locally to generate your Google OAuth token.
Covers all scopes TheChaosCalmer needs:
  - Gmail read (school emails forwarded from Outlook)
  - Gmail send (morning briefing to parents)
  - Google Calendar (pickup conflict detection)

Usage:
  python3 generate_token.py

It opens a browser, you sign in with Google, it prints the token JSON.
Copy the full JSON and set it as GOOGLE_TOKEN_JSON environment variable.
"""

import json
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar",
]

def main():
    flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
    creds = flow.run_local_server(port=0)

    token = {
        "token":         creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri":     creds.token_uri,
        "client_id":     creds.client_id,
        "client_secret": creds.client_secret,
        "scopes":        list(creds.scopes),
    }

    print("\n" + "=" * 60)
    print("SUCCESS! Copy everything between the lines below")
    print("and set it as your GOOGLE_TOKEN_JSON env variable:")
    print("=" * 60)
    print(json.dumps(token))
    print("=" * 60)
    print("\nExample:")
    print("export GOOGLE_TOKEN_JSON='" + json.dumps(token)[:60] + "...'")
    print("\nIMPORTANT: Use single quotes around the JSON value!")

    with open("token.json", "w") as f:
        json.dump(token, f, indent=2)
    print("\nAlso saved to token.json for reference.")

if __name__ == "__main__":
    main()
