"""Phase 2 - FastAPI backend.
Run from inside backend/:  uvicorn main:app --reload
Test at:                   http://localhost:8000/docs"""
import os
import tempfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import RedirectResponse

from app.data.role_presets import ROLE_PRESETS
from app.database import init_db, list_analyses, save_analysis
from app.services.ats_engine import score_resume
from app.services.resume_parser import parse_resume
from app.services.skill_gap import analyze_gap

app = FastAPI(title="AI Campus Placement Assistant", version="2.0")
init_db()


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")   # frontend replaces this in Phase 3


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/roles")
def roles():
    return list(ROLE_PRESETS)


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...), role: str = Form("auto")):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Upload your resume as a PDF file.")
    if role != "auto" and role not in ROLE_PRESETS:
        raise HTTPException(400, f"Unknown role. Use 'auto' or one of /api/roles.")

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
        raise HTTPException(400, "No text found in this PDF. Use a text-based PDF, not a scanned image.")

    ats = score_resume(parsed, None if role == "auto" else role)
    gap = analyze_gap(parsed["raw_text"], ats["role"])
    analysis_id = save_analysis(file.filename, ats["role"], ats["score"], ats["match_percent"])

    resume = {k: parsed[k] for k in ("name", "email", "phone", "linkedin", "github", "word_count")}
    resume["sections"] = [s for s in parsed["sections"] if s != "header"]
    return {"id": analysis_id, "auto_detected": role == "auto", "resume": resume, "ats": ats, "gap": gap}


@app.get("/api/analyses")
def analyses(limit: int = 20):
    return list_analyses(limit)
