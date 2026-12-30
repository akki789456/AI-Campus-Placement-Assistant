"""Week-by-week learning roadmap for missing skills, with free resources.
AI plans the weeks when available; resources always come from this verified list (no invented links)."""
from urllib.parse import quote_plus

from app.data.certificates import CERTIFICATES
from app.services.llm_service import ask_json

RESOURCES = {
    "python": ("Official Python Tutorial", "https://docs.python.org/3/tutorial/"),
    "java": ("Learn Java (dev.java)", "https://dev.java/learn/"),
    "c++": ("LearnCpp", "https://www.learncpp.com/"),
    "javascript": ("javascript.info", "https://javascript.info/"),
    "typescript": ("TypeScript Handbook", "https://www.typescriptlang.org/docs/handbook/intro.html"),
    "html": ("MDN: Learn web development", "https://developer.mozilla.org/en-US/docs/Learn"),
    "css": ("MDN: Learn web development", "https://developer.mozilla.org/en-US/docs/Learn"),
    "react": ("React: Learn", "https://react.dev/learn"),
    "node.js": ("Node.js: Learn", "https://nodejs.org/en/learn"),
    "fastapi": ("FastAPI Tutorial", "https://fastapi.tiangolo.com/tutorial/"),
    "rest api": ("FastAPI Tutorial", "https://fastapi.tiangolo.com/tutorial/"),
    "sql": ("SQLBolt", "https://sqlbolt.com/"),
    "git": ("Learn Git Branching", "https://learngitbranching.js.org/"),
    "linux": ("Linux Journey", "https://linuxjourney.com/"),
    "docker": ("Docker: Get started", "https://docs.docker.com/get-started/"),
    "kubernetes": ("Kubernetes Basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/"),
    "machine learning": ("Google ML Crash Course", "https://developers.google.com/machine-learning/crash-course"),
    "deep learning": ("fast.ai Practical Deep Learning", "https://course.fast.ai/"),
    "pandas": ("pandas Getting Started", "https://pandas.pydata.org/docs/getting_started/intro_tutorials/"),
    "numpy": ("NumPy for Beginners", "https://numpy.org/doc/stable/user/absolute_beginners.html"),
    "statistics": ("Khan Academy: Statistics", "https://www.khanacademy.org/math/statistics-probability"),
    "system design": ("System Design Primer", "https://github.com/donnemartin/system-design-primer"),
    "data structures": ("NeetCode Roadmap", "https://neetcode.io/roadmap"),
    "algorithms": ("NeetCode Roadmap", "https://neetcode.io/roadmap"),
    "prompt engineering": ("Prompt Engineering Guide", "https://www.promptingguide.ai/"),
    "llm": ("Hugging Face LLM Course", "https://huggingface.co/learn/llm-course"),
}

STAGES = [
    ("Core concepts", "Go through the basics and write small examples daily."),
    ("Hands-on practice", "Solve 10-15 practice problems or exercises."),
    ("Mini project", "Build a small project and push it to GitHub."),
]


def _resources(skill: str) -> list[dict]:
    name, url = RESOURCES.get(skill.lower(), (f"YouTube: {skill} tutorials",
                                               f"https://www.youtube.com/results?search_query={quote_plus(skill + ' tutorial')}"))
    res = [{"name": name, "url": url}]
    for cert, provider, cost in CERTIFICATES.get(skill.lower(), [])[:1]:
        res.append({"name": f"Certificate: {cert} ({provider}, {cost})", "url": ""})
    return res


def _rule_plan(skills: list[str], weeks: int) -> list[dict]:
    study = weeks - 1                      # last week = portfolio project
    plan = []
    if len(skills) >= study:               # several skills share a week
        groups = [skills[i::study] for i in range(study)]
        for i, g in enumerate(groups):
            if len(g) == 1:
                s = g[0]
                topics = [f"Core concepts of {s}", f"Practice exercises on {s}", f"Use {s} in a small example"]
                practice = f"Build one small example using {s} and push it to GitHub."
            else:
                topics = [f"{s}: core concepts and practice exercises" for s in g]
                practice = "Write short notes and one small program per skill."
            plan.append({"week": i + 1, "skills": g, "focus": ", ".join(g), "topics": topics, "practice": practice})
    else:                                  # each skill gets 1-3 weeks
        base, extra = divmod(study, len(skills))
        wk = 1
        for i, s in enumerate(skills):
            for stage in range(base + (1 if i < extra else 0)):
                title, task = STAGES[min(stage, 2)]
                plan.append({"week": wk, "skills": [s], "focus": f"{s} - {title}",
                             "topics": [f"{title} of {s}"], "practice": task})
                wk += 1
    return plan


def build_roadmap(role: str, skills: list[str], weeks: int) -> dict:
    weeks = weeks if weeks in (4, 8, 12) else 8
    skills = skills[:10]
    final = (f"Build one portfolio project for {role} using {', '.join(skills[:3])}. "
             "Add it to GitHub, your resume and LinkedIn Featured.")
    if not skills:
        return {"source": "rule-based", "role": role, "weeks": [], "final_project": final,
                "note": "No missing skills for this role. Focus on projects and interview prep."}

    prompt = (
        f"Create a {weeks - 1}-week learning plan for an Indian engineering fresher targeting '{role}'. "
        f"Skills to learn, in priority order: {', '.join(skills)}. Each week focuses on 1-2 of these skills "
        "(use the exact skill names). Give 3 short topics and 1 practice task per week.\n"
        'Return JSON: {"weeks": [{"week": 1, "skills": [""], "focus": "", "topics": ["", "", ""], "practice": ""}]}'
    )
    data = ask_json(prompt)
    ok = isinstance(data, dict) and isinstance(data.get("weeks"), list) and len(data["weeks"]) >= 2
    plan = data["weeks"][:weeks - 1] if ok else _rule_plan(skills, weeks)

    out = []
    for i, w in enumerate(plan):
        if not isinstance(w, dict):
            continue
        wskills = [s for s in (w.get("skills") or []) if isinstance(s, str)] or skills[:1]
        out.append({"week": i + 1, "focus": str(w.get("focus", ", ".join(wskills))),
                    "topics": [str(t) for t in (w.get("topics") or [])][:4],
                    "practice": str(w.get("practice", "")),
                    "resources": [r for s in wskills for r in _resources(s)][:3]})
    out.append({"week": len(out) + 1, "focus": "Portfolio project", "topics": [final],
                "practice": "Write a README with screenshots and deploy if possible.", "resources": []})
    return {"source": "ai" if ok else "rule-based", "role": role, "weeks": out, "final_project": final}
