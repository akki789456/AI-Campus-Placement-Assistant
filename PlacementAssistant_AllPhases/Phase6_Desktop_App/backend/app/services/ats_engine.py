"""Rule-based ATS scoring (100 pts) with a transparent breakdown."""
import re
from app.data.role_presets import ROLE_PRESETS
from app.services.skill_matcher import match_skills

ACTION_VERBS = [
    "built", "developed", "designed", "implemented", "created", "led", "optimized",
    "improved", "automated", "deployed", "analyzed", "integrated", "reduced", "increased",
]
CORE_SECTIONS = ["education", "skills", "projects", "experience"]


def detect_role(text: str) -> str:
    """Best-fit role = #1 of the same ranking shown in 'Top job matches'."""
    return rank_roles(text, top=1)[0]["role"]


def rank_roles(text: str, top: int = 5) -> list[dict]:
    """Fit % for every role (required skills count double), best first."""
    ranked = []
    for role, p in ROLE_PRESETS.items():
        req_hit, req_miss = match_skills(text, p["required"])
        nice_hit, _ = match_skills(text, p["nice"])
        fit = round(100 * (2 * len(req_hit) + len(nice_hit)) / (2 * len(p["required"]) + len(p["nice"])))
        ranked.append({"role": role, "fit_percent": fit,
                       "matched": req_hit + nice_hit, "missing_required": req_miss})
    ranked.sort(key=lambda r: -r["fit_percent"])
    return ranked[:top]


def score_resume(parsed: dict, role: str | None = None) -> dict:
    text = parsed["raw_text"]
    role = role if role in ROLE_PRESETS else detect_role(text)
    preset = ROLE_PRESETS[role]

    req_hit, req_miss = match_skills(text, preset["required"])
    nice_hit, nice_miss = match_skills(text, preset["nice"])

    # 1. Keywords (50): required 40, nice-to-have 10
    kw = 40 * len(req_hit) / len(preset["required"]) + 10 * len(nice_hit) / len(preset["nice"])

    # 2. Sections (20)
    present = [s for s in CORE_SECTIONS if s in parsed["sections"]]
    sec = 20 * len(present) / len(CORE_SECTIONS)

    # 3. Contact (10)
    contact = sum(2.5 for k in ["email", "phone", "linkedin", "github"] if parsed.get(k))

    # 4. Action verbs (10): 5+ distinct verbs = full marks
    verbs = [v for v in ACTION_VERBS if re.search(rf"\b{v}\b", text, re.I)]
    act = min(10, 2 * len(verbs))

    # 5. Length (10): 300-800 words ideal for a fresher
    wc = parsed["word_count"]
    length = 10 if 300 <= wc <= 800 else 6 if 200 <= wc <= 1000 else 2

    tips = []
    if req_miss:
        tips.append(f"Add required {role} skills (if you have them): {', '.join(req_miss)}")
    missing_sec = [s for s in CORE_SECTIONS if s not in present]
    if missing_sec:
        tips.append(f"Add clear section headings: {', '.join(missing_sec)}")
    if not parsed.get("linkedin"):
        tips.append("Add your LinkedIn profile URL")
    if not parsed.get("github"):
        tips.append("Add your GitHub profile URL")
    if len(verbs) < 5:
        tips.append("Start bullet points with action verbs (built, deployed, optimized...)")
    if wc < 300:
        tips.append("Resume is thin: add project details with measurable results")
    elif wc > 800:
        tips.append("Resume is long: trim to one page for fresher roles")

    breakdown = {
        "keywords": round(kw, 1), "sections": round(sec, 1), "contact": contact,
        "action_verbs": act, "length": length,
    }
    return {
        "role": role,
        "score": round(sum(breakdown.values())),
        "match_percent": round(100 * (len(req_hit) + len(nice_hit)) /
                               (len(preset["required"]) + len(preset["nice"]))),
        "breakdown": breakdown,
        "matched_skills": req_hit + nice_hit,
        "missing_required": req_miss,
        "missing_nice": nice_miss,
        "tips": tips,
    }
