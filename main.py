"""
CivicPulse AI — Replit-ready backend
Serves the live demo frontend AND a real /api/classify endpoint that
calls Claude server-side (so no API key is ever exposed to the browser).

SETUP ON REPLIT:
1. Create a new Repl -> Python template -> import/paste these files.
2. Open the "Secrets" (lock icon) tab and add:
       ANTHROPIC_API_KEY = your_key_here
3. Click "Run". Replit will install requirements.txt and start uvicorn.
4. Your live URL (shown at the top of the webview) is the demo link
   you can paste into the hackathon submission form.
"""
import os
import json
import uuid
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="CivicPulse AI")

DEPARTMENTS = ["Roads", "Sanitation", "Water Supply", "Street Lighting", "General"]


class ReportIn(BaseModel):
    description: str


class Ticket(BaseModel):
    id: str
    description: str
    category: str
    severity: str
    priority_score: int
    department: str
    created_at: str


TICKETS: List[Ticket] = []


def classify_report(description: str) -> dict:
    """Calls Claude server-side. Falls back to keyword rules if no key is set,
    so the app still runs end-to-end while you're setting up your API key."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if api_key:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""You are the classification engine for a civic-issue reporting platform called CivicPulse AI.
Read the citizen report below and return ONLY a raw JSON object (no prose, no markdown fences) with exactly these keys:
- "category": one of ["Pothole","Garbage","Streetlight","Water Leak","Other"]
- "severity": one of ["Low","Medium","High"]
- "department": one of {json.dumps(DEPARTMENTS)}
- "priority_score": integer from 1 to 100 (higher = more urgent)

Report: "{description}\""""
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        cleaned = text.replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)

    # Fallback so the demo still works before ANTHROPIC_API_KEY is configured
    text = description.lower()
    if "pothole" in text or "road" in text:
        return {"category": "Pothole", "severity": "High", "department": "Roads", "priority_score": 80}
    if "garbage" in text or "trash" in text:
        return {"category": "Garbage", "severity": "Medium", "department": "Sanitation", "priority_score": 55}
    if "light" in text:
        return {"category": "Streetlight", "severity": "Low", "department": "Street Lighting", "priority_score": 30}
    if "water" in text or "leak" in text:
        return {"category": "Water Leak", "severity": "High", "department": "Water Supply", "priority_score": 85}
    return {"category": "Other", "severity": "Medium", "department": "General", "priority_score": 40}


@app.post("/api/classify", response_model=Ticket)
def classify(report: ReportIn):
    if not report.description.strip():
        raise HTTPException(400, "description is required")
    result = classify_report(report.description)
    ticket = Ticket(
        id=str(uuid.uuid4())[:8],
        description=report.description,
        category=result.get("category", "Other"),
        severity=result.get("severity", "Medium"),
        priority_score=int(result.get("priority_score", 40)),
        department=result.get("department", "General"),
        created_at=datetime.utcnow().isoformat(),
    )
    TICKETS.append(ticket)
    return ticket


@app.get("/api/reports", response_model=List[Ticket])
def list_reports():
    return sorted(TICKETS, key=lambda t: t.priority_score, reverse=True)


@app.get("/api/stats")
def stats():
    counts = {d: 0 for d in DEPARTMENTS}
    for t in TICKETS:
        counts[t.department] = counts.get(t.department, 0) + 1
    return {"total_open": len(TICKETS), "by_department": counts}


@app.get("/api/health")
def health():
    return {"status": "ok", "genai_configured": bool(os.environ.get("ANTHROPIC_API_KEY"))}


# Serve the frontend (static/index.html + assets)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
