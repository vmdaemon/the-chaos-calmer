# OpenCode Prompt — TheChaosCalmer Setup

Paste this into OpenCode to finish setting up TheChaosCalmer.

---

## Architecture (final, confirmed working)

School emails → Outlook → forwarded to Gmail → TheChaosCalmer reads Gmail
                                                        ↓
                                              Gemini AI parses alerts
                                                        ↓
                                          Google Calendar conflict check
                                                        ↓
                                          Morning briefing sent to both parents

No Outlook IMAP. No Azure. Just Gmail API + Google Calendar API + Gemini.

---

## What's already done

- Outlook forwarding to vardhan.ei@gmail.com is ACTIVE
- Gemini API key is READY
- Google Cloud project exists, Gmail API + Calendar API enabled
- credentials.json is downloaded
- All code files are written and in this folder

---

## What needs to be done

1. Personalise config.py with family details
2. Generate Google OAuth token (covers Gmail + Calendar)
3. Test locally
4. Push to GitHub
5. Add GitHub Secrets
6. Trigger first run

---

## Task 1 — Personalise config.py

Ask me for:
- Dad's name and Gmail address
- Mum's name and email address
- Child 1 name (age 6, elementary school name)
- Child 2 name (age 3, preschool name)
- School email senders to watch (e.g. lcps.org, loudoun.edu)
- Default pickup schedule per weekday
- School dismissal time

Update config.py with my answers.

---

## Task 2 — Generate Google OAuth token

The token needs these 3 scopes:
  https://www.googleapis.com/auth/gmail.readonly
  https://www.googleapis.com/auth/gmail.send
  https://www.googleapis.com/auth/calendar

Step 1 — install dependencies:
```bash
cd the-chaos-calmer
pip3 install -r requirements.txt
```

If pip is blocked by proxy try:
```bash
pip3 install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

Step 2 — run the token generator:
```bash
python3 generate_token.py
```

This opens a browser. Sign in with the Google account that owns
vardhan.ei@gmail.com. It prints a single-line JSON token.

Step 3 — set the token (use SINGLE quotes — critical for JSON):
```bash
export GOOGLE_TOKEN_JSON='PASTE_THE_SINGLE_LINE_JSON_HERE'
```

Verify it worked:
```bash
python3 -c "import os,json; d=json.loads(os.environ['GOOGLE_TOKEN_JSON']); print('OK — refresh_token:', d['refresh_token'][:20],'...')"
```

If you see "OK — refresh_token: ..." it's working.

Also set the other env vars:
```bash
export GEMINI_API_KEY="your-gemini-key-here"
export GOOGLE_CREDENTIALS_JSON='PASTE_FULL_CONTENTS_OF_credentials.json_HERE'
```

---

## Task 3 — Test locally

```bash
python3 agent.py morning
```

Expected output:
============================================================
TheChaosCalmer — [weekday, date time]
============================================================
[1/3] Scanning school emails from Outlook...
  Found X school-related emails in Gmail
[2/3] Checking family calendar conflicts...
  Pickup owner today: [name]
[3/3] Building routine briefing...
 Composing morning briefing with Gemini...
  Email sent to dad@email.com
  Email sent to mum@email.com
 Done! Morning briefing sent.

Common errors and fixes:

ERROR: json.decoder.JSONDecodeError on GOOGLE_TOKEN_JSON
FIX: Re-export using single quotes:
  export GOOGLE_TOKEN_JSON='{"token":...}'
  Never use double quotes around JSON values in bash.

ERROR: insufficient authentication scopes
FIX: Delete token.json and re-run generate_token.py
  The old token was missing gmail.readonly scope.

ERROR: Gmail API not enabled
FIX: Go to console.cloud.google.com → APIs → Enable Gmail API

---

## Task 4 — Push to GitHub

```bash
cd the-chaos-calmer

cat > .gitignore << 'EOF'
credentials.json
token.json
.env
__pycache__/
*.pyc
EOF

git init
git add .
git commit -m "TheChaosCalmer initial commit"
```

With GitHub CLI:
```bash
gh repo create vmdaemon/the-chaos-calmer --private --push --source=.
```

Without GitHub CLI:
```bash
git remote add origin https://github.com/vmdaemon/the-chaos-calmer.git
git branch -M main
git push -u origin main
```

---

## Task 5 — Add GitHub Secrets

Go to:
https://github.com/vmdaemon/the-chaos-calmer/settings/secrets/actions

Add these 3 secrets (no longer need Outlook credentials!):

| Secret name             | Value                                    |
|-------------------------|------------------------------------------|
| GEMINI_API_KEY          | Your Gemini key from aistudio.google.com |
| GOOGLE_CREDENTIALS_JSON | Full contents of credentials.json        |
| GOOGLE_TOKEN_JSON       | Single-line JSON from generate_token.py  |

With GitHub CLI:
```bash
gh secret set GEMINI_API_KEY --repo vmdaemon/the-chaos-calmer
gh secret set GOOGLE_CREDENTIALS_JSON --repo vmdaemon/the-chaos-calmer
gh secret set GOOGLE_TOKEN_JSON --repo vmdaemon/the-chaos-calmer
```

---

## Task 6 — First GitHub Actions run

1. Go to https://github.com/vmdaemon/the-chaos-calmer/actions
2. Click TheChaosCalmer in the left panel
3. Click "Run workflow" → select morning → Run
4. Watch live logs
5. Check email inboxes for the morning briefing

---

## Success criteria

- [ ] python3 agent.py morning completes without errors
- [ ] Both parents receive the morning briefing email
- [ ] GitHub Actions run succeeds
- [ ] School emails forwarded from Outlook appear in briefing

---

## My info

- GitHub: https://github.com/vmdaemon
- Mac, Python 3.12
- Google account: vardhan.ei@gmail.com
- Outlook forwarding to Gmail: already active

Start with Task 1 — ask me for family details interactively.
