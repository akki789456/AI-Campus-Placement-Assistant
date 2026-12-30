# AI Campus Placement Assistant (Desktop App)

Upload a resume PDF, choose a job role, and get an ATS score, skill match %, skill gap,
top 3 job matches with live job-search links (LinkedIn, Naukri, Internshala, Indeed),
LinkedIn profile boost, resume bullet rewriter, learning roadmap, cover letter,
resume fixes, certificate suggestions, AI interview questions and company lookup.
Works without an API key (rule-based mode); Groq or Gemini adds AI features on top.

## Run as desktop app (Windows PowerShell)
```powershell
cd PlacementAssistant
.\run_app.ps1
```
Opens in its own window (no browser). Build a double-click .exe with `.\build_exe.ps1`
(output: `backend\dist\PlacementAssistant.exe`; keep `.env` next to it for AI).

## Run in the browser (Windows PowerShell)
Option A, one click:
```powershell
cd PlacementAssistant
.\run.ps1
```
Then open http://localhost:8000
If PowerShell blocks the script, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Option B, manual:
```powershell
cd PlacementAssistant\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Set-Content -Encoding ascii .env "GROQ_API_KEY=YOUR_KEY"
uvicorn main:app --reload
```
Open http://localhost:8000 (API docs: http://localhost:8000/docs)

Terminal-only test: `python cli.py "path\to\resume.pdf"`

## Run with Docker (optional)
```powershell
docker build -t placement-assistant .
docker run -p 8000:8000 --env-file backend/.env placement-assistant
```

## Build phases
| Phase | Built |
|---|---|
| 1. Core engine | Resume parser, whole-word skill matcher, ATS score (100 pts), skill gap, 20 role presets, CLI |
| 2. Backend | FastAPI endpoints, SQLite via SQLAlchemy |
| 3. Frontend | HTML/CSS/JS single page served by FastAPI |
| 4. AI layer | Groq + Gemini (retry + model fallback), certificates, interview questions, company lookup (TF-IDF + Gemini) |
| 5. Packaging | Docker, run script, README |
| 6. Desktop app | pywebview window, .exe build, resume rewriter, learning roadmap, cover letter |

## Structure
```
PlacementAssistant/
├── run_app.ps1, build_exe.ps1   desktop app + .exe build
├── run.ps1, Dockerfile, README.md   browser version
├── frontend/                    index.html, style.css, app.js
└── backend/
    ├── main.py                  FastAPI app (API + serves frontend)
    ├── desktop.py               desktop window (pywebview) around the same app
    ├── cli.py                   terminal test of the core engine
    ├── requirements.txt, .env.example
    └── app/
        ├── database.py          SQLite: analyses + company cache
        ├── data/                role_presets.py, certificates.py, companies.json
        └── services/
            ├── resume_parser.py        pdfplumber: text, contact, sections
            ├── skill_matcher.py        whole-word + alias matching
            ├── ats_engine.py           ATS score + role auto-detect + tips
            ├── skill_gap.py            learn first / learn next
            ├── llm_service.py          Groq -> Gemini, retry + model fallback
            ├── certificate_service.py  preset map -> AI fallback
            ├── interview_service.py    AI -> question bank fallback
            └── company_service.py      local KB (TF-IDF) -> AI fallback
```

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Server status and whether AI is on |
| GET | /api/roles | 20 job roles |
| POST | /api/analyze | Resume PDF + role (or `auto`) -> full report |
| GET | /api/analyses | Saved past analyses |
| POST | /api/linkedin | LinkedIn improvement for an analysis id |
| POST | /api/rewrite | Rewrite resume bullets |
| POST | /api/roadmap | Learning roadmap for a role |
| POST | /api/cover-letter | Cover letter for company + role |
| POST | /api/interview | Interview questions for a role |
| POST | /api/company | Company hiring info |

## ATS score (100)
Keywords 50 (required 40 + nice-to-have 10) · Sections 20 · Contact 10 · Action verbs 10 · Length 10
