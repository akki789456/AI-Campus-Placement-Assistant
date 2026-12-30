"""LinkedIn profile improvement: headline, About section, skills to add, featured projects, checklist.
AI (Groq/Gemini) writes the text from the resume; templates are used if AI is off or fails."""
import re

from app.data.role_presets import ROLE_PRESETS
from app.services.llm_service import ask_json
from app.services.skill_matcher import match_skills


NICE_NAMES = {
    "html": "HTML", "css": "CSS", "sql": "SQL", "nosql": "NoSQL", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "fastapi": "FastAPI", "node.js": "Node.js", "next.js": "Next.js", "javascript": "JavaScript",
    "typescript": "TypeScript", "c": "C", "c++": "C++", "r": "R", "iot": "IoT", "llm": "LLMs", "nlp": "NLP",
    "rest api": "REST APIs", "aws": "AWS", "gcp": "GCP", "ci/cd": "CI/CD", "oop": "OOP", "mqtt": "MQTT",
    "node-red": "Node-RED", "ibm watson iot": "IBM Watson IoT", "mlops": "MLOps", "rag": "RAG", "ui design": "UI Design",
    "power bi": "Power BI", "scikit-learn": "scikit-learn", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
    "github": "GitHub", "ios": "iOS", "swiftui": "SwiftUI", "siem": "SIEM", "owasp": "OWASP", "numpy": "NumPy",
}


def nice(skill: str) -> str:
    return NICE_NAMES.get(skill, skill.title())


def all_resume_skills(text: str, role: str) -> list[str]:
    """Preset skills found on the resume: target role's skills first, then the rest (all 20 roles)."""
    p = ROLE_PRESETS[role]
    first = match_skills(text, p["required"] + p["nice"])[0]
    pool = sorted({s for r in ROLE_PRESETS.values() for s in r["required"] + r["nice"]} - set(first))
    return [nice(s) for s in first + match_skills(text, pool)[0]]


def _checklist(parsed: dict) -> list[dict]:
    url = parsed.get("linkedin") or ""
    slug = url.rstrip("/").split("/")[-1] if url else ""
    custom = bool(slug) and not re.search(r"\d{3,}|-[0-9a-f]{6,}$", slug)
    return [
        {"item": "LinkedIn URL on your resume", "done": bool(url),
         "tip": "Add linkedin.com/in/your-name in the resume header."},
        {"item": "Custom profile URL", "done": custom,
         "tip": "Profile → Edit public profile & URL → use your name without random numbers."},
        {"item": "GitHub linked", "done": bool(parsed.get("github")),
         "tip": "Add GitHub in Contact info and link repos in Featured."},
        {"item": "Professional photo and banner", "done": None,
         "tip": "Clear face photo, plain background; banner with your role and skills."},
        {"item": "Open to Work (recruiters only)", "done": None,
         "tip": "Set job titles and locations; choose 'Recruiters only' if you don't want the green frame."},
        {"item": "Projects in Featured", "done": None,
         "tip": "Pin your 2 best projects with GitHub or demo links."},
        {"item": "Certifications section filled", "done": None,
         "tip": "Add each certificate with its credential link."},
        {"item": "Post about your work", "done": None,
         "tip": "One short post per project: problem, what you built, what you learned."},
    ]


def _templates(role: str, skills: list[str], text: str) -> dict:
    top = skills[:3] or ["Problem Solving"]
    student = "B.Tech Student" if re.search(r"b\.?\s?tech", text, re.I) else "Student"
    return {
        "headlines": [
            f"Aspiring {role} | {' · '.join(top)}",
            f"{student} | {role} | {' · '.join(top)}",
            f"Building projects with {', '.join(top[:2])} | Open to {role} internships",
        ],
        "about": (
            f"I am a {student.replace('Student', 'student')} working towards becoming a {role}. "
            f"I work with {', '.join(skills[:6]) or 'core programming skills'}, and I learn best by building projects. "
            "I enjoy turning ideas into working software and writing clean, understandable code. "
            f"I am currently looking for {role} internships and fresher roles where I can learn from a strong team "
            "and contribute from day one. Feel free to connect or message me."
        ),
        "featured": [],
    }


def improve_linkedin(parsed: dict, role: str) -> dict:
    text = parsed["raw_text"]
    skills = all_resume_skills(text, role)
    fallback = _templates(role, skills, text)
    prompt = (
        "You are a LinkedIn profile coach for Indian engineering freshers. Using ONLY facts from the "
        "resume below (do not invent companies, numbers or achievements), write:\n"
        f"1. 3 LinkedIn headlines (max 120 characters each) targeting the role '{role}'.\n"
        "2. An About section in first person, 100-150 words, friendly and professional, ending with what "
        "roles they are open to.\n"
        "3. Up to 2 Featured project blurbs (title + 1-2 sentence description) from the resume's projects.\n"
        'Return JSON: {"headlines": ["", "", ""], "about": "", "featured": [{"title": "", "description": ""}]}\n\n'
        f"RESUME:\n{text[:3500]}"
    )
    data = ask_json(prompt)
    ok = (isinstance(data, dict) and isinstance(data.get("headlines"), list)
          and data["headlines"] and isinstance(data.get("about"), str) and data["about"].strip())
    result = {
        "source": "ai" if ok else "template",
        "headlines": [str(h) for h in data["headlines"][:3]] if ok else fallback["headlines"],
        "about": data["about"].strip() if ok else fallback["about"],
        "featured": [f for f in (data.get("featured") or []) if isinstance(f, dict)][:2] if ok else [],
    }
    result["skills_to_add"] = skills[:20]
    result["checklist"] = _checklist(parsed)
    return result
