# Real-Time Land Acquisition Monitoring Agent

A working web application that tracks land-acquisition cases, detects overdue and at-risk milestones,
answers questions from **approved** procedures with citations, and produces decision-support reports.

It runs on your machine with Python only. No database server, build step or internet access is needed.
Email, chat webhooks and AI (free with a Google Gemini key) are optional add-ons you switch on with your own credentials.

---

## 1. Quick start (about 2 minutes)

Requires **Python 3.10+**.

**macOS / Linux**
```bash
cd land-acquisition-monitor
./start.sh
```

**Windows**
```bat
cd land-acquisition-monitor
start.bat
```

Then open **http://localhost:5000** and sign in.

Manual alternative:
```bash
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                 # add --reset to wipe data and reload the sample data
```

### Demo accounts (password `demo123` for all)

| Username | Name / designation | Role |
|---|---|---|
| `admin` | Sreeja Pillai, LA Cell Administrator | admin: approves procedures, adds users |
| `anitha` | Anitha Menon, Special Tahsildar (LA) | officer |
| `rahul` | Rahul Nair, Deputy Collector (LA) | officer |
| `fathima` | Fathima Beevi, Taluk Surveyor | officer |
| `joseph` | Joseph Kurian, Revenue Inspector | officer |
| `viewer` | Meera Krishnan, Planning Observer | read-only |

Change these passwords (or add real users in **Settings**) before any shared use.

---

## 2. Five-minute demo script

1. **Dashboard**: 9 sample Kerala cases. Dates are relative to today, so there is always a mix of red, amber and
   green cases with explained alerts: overdue, at-risk, stale and statutory deadlines under the RFCTLARR Act.
2. **Cases → LA/KZD/2025/014**: open the case to see recommended actions, each with a reason and a procedure reference.
   Open **Milestones → Update**, change progress, add a note. The agent re-checks the case immediately, and
   **Change history** shows your change and the agent's actions.
3. **New case intake → Start intake**: upload the 3 files in `sample_docs/`. The agent extracts the fields, shows
   the source text for each value, and flags the **missing taluk** and the **conflicting area and survey numbers**.
   Fill the taluk (e.g. *Udumbanchola*), pick the correct values, tick the review box and confirm. Monitoring starts
   at once and, because the Sec 11 date is in the documents, raises a statutory-deadline warning.
4. **Ask procedures**: click a sample question. Answers cite the approved procedure sections. Ask
   *"Can we use drone survey?"*: it refuses, because only a **draft** procedure covers that. Approve the draft as
   `admin` in **Procedure library** and ask again.
5. **What if it slips?** On case LA/KZD/2025/014, scroll to the delay simulator, enter 45 days for the R&R milestone
   and click Simulate: the Sec 19 declaration would be 35 days late, and the largest safe delay is shown.
6. **Timeline and map**: open the case's **Milestones** tab for the Gantt view, and **Case map** for all cases on a
   map of Kerala.
7. **Reports**: portfolio report (HTML/PDF/CSV) and per-case decision-support reports (HTML/PDF).

---

## 3. What is built

### Case intake
- Form plus multi-file upload (PDF, DOCX, TXT/MD, and scanned PDFs or photos through **OCR** in English and
  Malayalam when Tesseract is installed. On a Mac: `brew install tesseract tesseract-lang`).
- **Field extraction** from documents: reference no., project, requiring body, district/taluk/village, survey numbers,
  area (acres/cents converted to hectares), landowners, compensation (lakh/crore), Sec 11 / Sec 19 dates, urgency.
  Rule-based by default, AI-assisted if you add an API key.
- **Flags** for missing required fields, conflicts between documents, conflicts between the form and the documents,
  and validation problems (e.g. Sec 19 date before Sec 11, an implausible area, an invalid date).
- **Human review gate**: nothing becomes case data until a signed-in officer ticks the review confirmation and
  confirms. The history records which values came from documents, which the reviewer overrode, and the flags at
  review time.

### Progress monitoring
- 12-stage milestone plan per case (requisition → SIA → expert group → Sec 11 → survey → objections → R&R → Sec 19 →
  Sec 21 → award → payment → possession), each with owner, start/target dates, status, progress and update notes.
- The **monitoring agent** runs in the background every 5 minutes, and immediately after any change. It detects:
  - **Overdue**: target passed and the milestone is not complete. Critical if more than 30 days late or blocked.
  - **At risk**: due within 14 days and progress well behind the expected rate, or blocked, or its predecessor is overdue.
  - **Stale**: no update for 21 days.
  - **Statutory**: Sec 19 within 12 months of Sec 11, award within 12 months of Sec 19, possession within 3 months
    of payment. It warns 60 days ahead, and also when the *current plan* would miss the limit.
- Every alert carries a plain-language **explanation**. Alerts auto-resolve when the condition clears; officers
  can acknowledge them.
- **In-app alerts**: bell and sidebar counters, plus pop-up toasts for new alerts (polled every 20 s).
- **Officer notifications** by email (SMTP) and/or webhook (Slack, Teams, Google Chat) when configured. Every attempt
  is logged as sent, failed or skipped.
- **Change history**: every create, edit, upload, alert, acknowledgement and report is logged with old/new values,
  the person or "Monitoring Agent", and the time. Edits to target dates and case data require a written reason.

### Visual views
- **Case map** of Kerala: every case as a circle coloured by risk and sized by area. Click a marker to open the case.
  (Map tiles from OpenStreetMap need an internet connection.)
- **Timeline (Gantt)** on each case: planned window, progress, completed dates, overdue portions and a "today" line.

### Decision support
- **What-if delay simulator**: choose a milestone and a delay. The agent moves the later milestones and re-checks
  the statutory limits (Sec 19, Sec 25, Sec 38), shows which would be breached, and gives the largest delay
  that keeps the currently-met limits. Nothing is saved.
- **Q&A grounded in approved procedures**: searches only procedures with status *approved*, cites passages, and says so
  when the procedures do not cover the question. Optionally applies the answer to a selected case.
- **Procedure library** with a draft → approved → retired workflow (approval is admin-only). Upload PDF, DOCX, TXT or
  Markdown; `#` headings become citable sections.
- **Recommended actions** per case, derived from its alerts and stage, each with "because" and a procedure reference.
- **Reports**: portfolio (HTML, PDF, milestone CSV for Excel) and per-case reports (HTML, PDF), including
  recommendations, alerts, milestones and history.

---

## 4. Configuration (optional)

Copy `.env.example` to `.env`, fill in what you need, and restart.

| Setting | Purpose |
|---|---|
| `SECRET_KEY` | Session signing key. **Set a long random value** for any shared deployment. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Email alerts to the assigned officer (uses the officer's email in Settings → Users). Gmail: `smtp.gmail.com`, port 587, with an App Password. |
| `WEBHOOK_URL` | Post alerts to a Slack/Teams/Google Chat incoming webhook. |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | **Free option.** Google Gemini key from https://aistudio.google.com/apikey. Turns on AI field extraction and written Q&A answers. Note: on Google's free tier, prompts may be used to improve Google's products, so use sample data, not confidential case files. |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Paid alternative (Anthropic Claude). |
| `LLM_PROVIDER` | `gemini` or `anthropic` if both keys are set. AI output always goes through human review and cites approved passages only. Use **Settings → Test AI connection** to check your key. |
| `MONITOR_INTERVAL_SECONDS`, `AT_RISK_WINDOW_DAYS`, `STALE_UPDATE_DAYS`, `STATUTORY_WARNING_DAYS` | Monitoring thresholds. |
| `APP_URL` | Base link used in notification emails. |

Check status at **Settings → Integrations**.

---

## 5. Project layout

```
land-acquisition-monitor/
├── run.py                    # start the server (python run.py [--reset] [--port 5000])
├── wsgi.py, Dockerfile, render.yaml   # production server and free Render hosting
├── start.sh / start.bat      # one-step setup + start
├── requirements.txt, .env.example
├── app/
│   ├── __init__.py           # app factory, starts the monitoring agent
│   ├── api.py                # REST API (intake, cases, milestones, alerts, Q&A, reports, users)
│   ├── extraction.py         # document text + field extraction, missing/conflict/validation flags
│   ├── monitoring.py         # the agent: overdue / at-risk / stale / statutory rules, scheduler
│   ├── notifications.py      # email + webhook delivery and logging
│   ├── procedures.py         # procedure library, search, grounded answers
│   ├── decision.py           # recommendations, case/portfolio data
│   ├── reports.py            # HTML + PDF reports
│   ├── workflow.py           # milestone template (RFCTLARR stages)
│   ├── audit.py, auth.py, db.py, llm.py, config.py, seed.py
│   └── static/               # web interface (index.html, app.js, styles.css)
├── procedures/               # sample procedures loaded at first start (3 approved, 1 draft)
├── sample_docs/              # demo intake documents (+ scripts/generate_sample_docs.py)
├── tests/test_app.py         # end-to-end tests: python -m pytest -q
└── data/                     # created at runtime: SQLite database + uploaded files
```

Storage is a single SQLite file (`data/lam.db`). Back it up by copying the `data/` folder.

---

## 6. Important notes before real use

- **The procedures in `procedures/` are sample summaries written for this demo.** They paraphrase the RFCTLARR Act,
  2013, but are not authoritative. Replace them with your office's approved procedures and State rules (upload them
  in the Procedure library, then approve them), and retire the samples.
- All sample cases, people and documents are fictional.
- Recommendations are decision support. Decisions rest with the competent authority.
- For deployment beyond a single machine: set `SECRET_KEY`, run behind HTTPS (e.g. `gunicorn "app:create_app()"`
  behind nginx), change the demo passwords, and back up `data/`. With multiple worker processes, each worker
  runs its own scan loop, which is safe but redundant. One worker with threads is enough for an office team.
- OCR needs the Tesseract program. Without it, scanned documents are stored and their fields are entered by hand.
  OCR output can contain small errors (try `sample_docs/04_scanned_requisition.png`), which is why every value
  is reviewed before it is saved.

---

## 7. Put it online (free, on Render)

The repo includes a `Dockerfile` and `render.yaml`, so Render can build and host it straight from GitHub.

1. Push this project to a GitHub repository (see the upload steps you used, or `git push`).
2. Sign in at **https://render.com** with your GitHub account.
3. Click **New + → Blueprint**, pick your `land-acquisition-monitor` repository, and click **Apply**.
   Render reads `render.yaml`, builds the Docker image (with OCR included) and starts the app. The first build
   takes about 5–10 minutes.
4. Optional: in the service's **Environment** tab, set `GEMINI_API_KEY` to your free key, then **Save** (it redeploys).
5. Open the `https://land-acquisition-monitor-xxxx.onrender.com` link Render shows, and sign in with `admin` / `demo123`.

What to expect on the free plan:
- The service **sleeps after 15 minutes without visitors**. The next visit takes about a minute to wake it.
  Open the link a minute before a demo.
- Storage is temporary: on every restart or wake-up the app starts again with the **fresh sample data**.
  That suits a public demo. For real use, move to a paid instance with a persistent disk, or switch the database
  to PostgreSQL.
- Because the demo is public, anyone with the link can sign in with the demo accounts. Change those passwords
  before putting real data in it.

Run the production server locally the same way Render does:
```bash
pip install -r requirements.txt
gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 1 --threads 8
```
