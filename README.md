# TheChaosCalmer

One agent that handles everything for a busy family with two working parents.

## What it does

### Every weekday morning at 6:45am
Sends both parents one email with:
- School alerts extracted from Gmail (picture day, field trips, forms due, dress-up days)
- Who owns pickup today (based on both calendars — auto-resolves conflicts)
- The day's routine at a glance
- A flag if both parents have a conflict near pickup time

### Every weekday at 5:00pm
Quick pickup reminder — confirms who is driving and alerts if there's a last-minute conflict.

### Every weekday at 6:30pm
Bedtime wind-down nudge with the routine timeline + a fresh AI-generated story starter for the kids.

---

## Setup

### Step 1 — Groq API key (free)
1. Go to [console.groq.com](https://console.groq.com), sign up free
2. Create an API key

### Step 2 — Google API (Gmail + Calendar)
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create project → Enable **Gmail API** and **Google Calendar API**
3. Create OAuth 2.0 Desktop credential → download `credentials.json`
4. Generate token via OAuth Playground (see EventsGuru README) or locally:
   ```bash
   python get_google_token.py
   ```
   Use scope: `https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.send https://www.googleapis.com/auth/calendar`

### Step 3 — Personalise config.py
Edit `config.py` with your family's real details:
- Parent names and email addresses
- Kids' names, ages, schools
- School email senders to watch
- Default pickup schedule
- Routine times

### Step 4 — Push to GitHub and add secrets
```bash
git init
git add .
git commit -m "TheChaosCalmer"
git remote add origin https://github.com/vmdaemon/the-chaos-calmer.git
git push -u origin main
```

Add 3 secrets in GitHub → Settings → Secrets → Actions:
| Secret | Value |
|---|---|
| `GROQ_API_KEY` | Your Groq key |
| `GOOGLE_CREDENTIALS_JSON` | Contents of credentials.json |
| `GOOGLE_TOKEN_JSON` | Token JSON from OAuth step |

### Step 5 — Test manually
Go to Actions → TheChaosCalmer → Run workflow → choose `morning`

---

## Schedule
| Time | What runs |
|---|---|
| 6:45am Mon–Fri | Morning briefing to both parents |
| 5:00pm Mon–Fri | Pickup reminder |
| 6:30pm Mon–Fri | Bedtime wind-down nudge |

---

## OpenCode setup prompt

Paste this into OpenCode to set it up end-to-end:

---

I have a Python agent called **TheChaosCalmer** for a busy family
(2 working parents, kids aged 6 and 3, no family support).

GitHub account: https://github.com/vmdaemon
Target repo: https://github.com/vmdaemon/the-chaos-calmer

The agent:
1. Scans Gmail for school notifications, extracts dates/actions
2. Reads both parents' Google Calendars, detects pickup conflicts, assigns ownership
3. Sends a 6:45am morning briefing email to both parents
4. Sends a 5pm pickup nudge
5. Sends a 6:30pm bedtime routine reminder with an AI story starter
6. Runs via GitHub Actions (free), uses Groq AI (free)

I have already:
- Groq API key ready
- Google Cloud project created, Gmail API + Calendar API enabled
- credentials.json downloaded
- All code files written

I need help with:
1. Fixing any pip/proxy issues to run get_google_token.py locally,
   OR using OAuth Playground to generate the token without pip install
2. Updating config.py with my real family details interactively
3. Creating the GitHub repo and pushing the code
4. Adding the 3 GitHub Secrets
5. Running a test of the morning briefing and verifying the email arrives
6. Checking the Gmail search query correctly finds school emails

Please start by helping me generate the Google OAuth token,
then work through each step in order.

---

## Cost: $0
| Component | Cost |
|---|---|
| GitHub Actions (3 runs/day × 5 days) | Free |
| Groq API | Free tier |
| Gmail API | Free |
| Google Calendar API | Free |
| **Total** | **$0** |
