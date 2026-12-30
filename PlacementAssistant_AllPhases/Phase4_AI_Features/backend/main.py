"""Phase 4 - AI Campus Placement Assistant with AI features (Groq / Gemini).
Run from inside backend/:  uvicorn main:app --reload   then open http://localhost:8000"""
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.data.role_presets import ROLE_PRESETS
from app.database import cache_get, cache_set, init_db, list_analyses, save_analysis
from app.services.ats_engine import rank_roles, score_resume
from app.services.certificate_service import suggest_certificates
from app.services.company_service import lookup_company
from app.services.interview_service import generate_questions
from app.services.job_links import job_links
from app.services.linkedin_service import improve_linkedin
from app.services.llm_service import ai_available, ai_provider
from app.services.resume_parser import parse_resume
from app.services.skill_gap import analyze_gap

app = FastAPI(title="AI Campus Placement Assistant", version="4.0")
init_db()
RECENT = {}   # analysis id -> (parsed resume, role); in memory for the LinkedIn helper


@app.get("/api/health")
def health():
    return {"status": "ok", "ai_enabled": ai_available(), "ai_provider": ai_provider()}


@app.get("/api/roles")
def roles():
    return list(ROLE_PRESETS)


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...), role: str = Form("auto")):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Upload your resume as a PDF file.")
    if role != "auto" and role not in ROLE_PRESETS:
        raise HTTPException(400, "Unknown role. Use 'auto' or one of /api/roles.")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await file.read())
        path = tmp.name
    try:
        parsed = parse_resume(path)
    except Exception:
        raise HTTPException(400, "This PDF could not be read. Export your resume again as a PDF and retry.")
    finally:
        os.remove(path)
    if parsed["word_count"] < 30:
        raise HTTPException(400, "No text found in this PDF. Scanned image resumes can't be read; use a text-based PDF.")

    ats = score_resume(parsed, None if role == "auto" else role)
    gap = analyze_gap(parsed["raw_text"], ats["role"])
    certs = suggest_certificates(gap["learn_first"] + gap["learn_next"][:3], ats["role"])
    top_roles = [{**r, "links": job_links(r["role"])} for r in rank_roles(parsed["raw_text"], top=3)]
    analysis_id = save_analysis(file.filename, ats["role"], ats["score"], ats["match_percent"])

    RECENT[analysis_id] = (parsed, ats["role"])
    if len(RECENT) > 50:
        RECENT.pop(next(iter(RECENT)))

    resume = {k: parsed[k] for k in ("name", "email", "phone", "linkedin", "github", "word_count")}
    resume["sections"] = [s for s in parsed["sections"] if s != "header"]
    return {"id": analysis_id, "auto_detected": role == "auto", "resume": resume,
            "ats": ats, "gap": gap, "certificates": certs,
            "top_roles": top_roles, "role_links": job_links(ats["role"])}


@app.get("/api/analyses")
def analyses(limit: int = 20):
    return list_analyses(limit)


class LinkedInRequest(BaseModel):
    id: int


@app.post("/api/linkedin")
def linkedin(req: LinkedInRequest):
    if req.id not in RECENT:
        raise HTTPException(404, "Resume not found (server restarted?). Check your resume again, then retry.")
    parsed, role = RECENT[req.id]
    return improve_linkedin(parsed, role)


class InterviewRequest(BaseModel):
    role: str
    skills: list[str] = []
    missing: list[str] = []


@app.post("/api/interview")
def interview(req: InterviewRequest):
    return generate_questions(req.role, req.skills, req.missing)


class CompanyRequest(BaseModel):
    name: str


@app.post("/api/company")
def company(req: CompanyRequest):
    if not req.name.strip():
        raise HTTPException(400, "Enter a company name.")
    return lookup_company(req.name.strip(), cache_get, cache_set)


# Serve the frontend at http://localhost:8000 (mounted last so /api routes win)
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
