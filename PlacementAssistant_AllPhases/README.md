# AI Campus Placement Assistant - All Phases

Each folder is a complete, runnable snapshot of the project at that phase.
Phase6_Desktop_App is the finished project (desktop app) to submit and demo.

| Folder | What it adds | Run |
|---|---|---|
| Phase1_Core_Engine | Resume parser, skill matcher, ATS score, skill gap, 20 roles | `python cli.py "resume.pdf"` |
| Phase2_Backend_API | FastAPI endpoints + SQLite | `uvicorn main:app --reload` then /docs |
| Phase3_Frontend | HTML/CSS/JS website | `uvicorn main:app --reload` then localhost:8000 |
| Phase4_AI_Features | Gemini, certificates, interview, company lookup | same as Phase 3 + `.env` key |
| Phase5_Final | Docker, run.ps1, README | `.\run.ps1` |
| Phase6_Desktop_App | Desktop window + .exe, resume rewriter, learning roadmap, cover letter | `.\run_app.ps1` |

Always run commands from inside that phase's `backend` folder (Phase 5 and 6: scripts run from the phase folder itself).
