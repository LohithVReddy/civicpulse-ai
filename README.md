# CivicPulse AI — Replit Project

A working, single-Repl version of the CivicPulse AI prototype: FastAPI
backend + a live frontend, with real GenAI classification powered by
Claude (server-side, so your API key is never exposed to the browser).

## How to run this on Replit

1. Go to replit.com → **Create Repl** → **Import from GitHub**
   (if you've pushed this folder to a repo), OR choose the **Python**
   template and upload/paste these files in directly:
   - `main.py`
   - `requirements.txt`
   - `.replit`
   - `static/index.html`

2. Open the **Secrets** tab (padlock icon in the left sidebar) and add:
   | Key | Value |
   |---|---|
   | `ANTHROPIC_API_KEY` | your Anthropic API key |

   (You can skip this step to try it first — it'll run on simple
   keyword-based fallback rules until the key is added.)

3. Click **Run**. Replit installs `requirements.txt` and starts the
   server with `uvicorn main:app --host 0.0.0.0 --port 8080`.

4. The webview panel shows your live URL
   (something like `https://civicpulse-ai.<yourname>.repl.co`).
   That URL is:
   - your **live demo** to click through during judging
   - your **deployment link** for the submission form

## Project structure

```
civicpulse-replit/
├── main.py              # FastAPI app: /api/classify, /api/reports, /api/stats + serves static/
├── requirements.txt
├── .replit              # tells Replit how to install + run
└── static/
    └── index.html       # citizen report form + admin dashboard (calls /api/*)
```

## Endpoints

- `POST /api/classify` — `{ "description": "..." }` → classifies + stores a ticket
- `GET  /api/reports`   — list all tickets, sorted by priority
- `GET  /api/stats`     — open count + per-department counts
- `GET  /api/health`    — `{ status, genai_configured }`

## Notes

- Tickets are stored in memory, so they reset when the Repl restarts.
  For the hackathon that's fine; for anything longer-lived, swap in
  Postgres (Replit has a built-in Postgres database you can add from
  the "Database" tab).
- If you want to push this to GitHub afterward: Replit has a **Git**
  pane (or `git init` in the Shell tab) to connect it to a new repo.
