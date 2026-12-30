"""Interview questions: Gemini first, question bank fallback."""
from app.services.llm_service import ask_json

BANK = {
    "python": ("What is the difference between a list and a tuple in Python?",
               "Lists are mutable, tuples are immutable; tuples are faster and hashable."),
    "sql": ("What is the difference between WHERE and HAVING?",
            "WHERE filters rows before grouping; HAVING filters groups after GROUP BY."),
    "oop": ("Explain the four pillars of OOP with an example.",
            "Encapsulation, abstraction, inheritance, polymorphism; use a real class from your project."),
    "javascript": ("What is the difference between let, const and var?",
                   "var is function-scoped; let/const are block-scoped; const cannot be reassigned."),
    "c++": ("What is the difference between a pointer and a reference?",
            "Pointers can be null and reassigned; references must be initialised and cannot be reseated."),
    "c": ("What is a dangling pointer?",
          "A pointer that still points to memory that has been freed or gone out of scope."),
    "machine learning": ("What is overfitting and how do you prevent it?",
                         "Model memorises training data; use more data, regularisation, cross-validation, simpler models."),
    "data structures": ("When would you use a hash map instead of an array?",
                        "When you need fast O(1) average lookup by key rather than by index."),
    "rest api": ("What are the main HTTP methods used in a REST API?",
                 "GET read, POST create, PUT/PATCH update, DELETE remove; APIs should be stateless."),
    "git": ("What is the difference between git merge and git rebase?",
            "Merge keeps history with a merge commit; rebase rewrites commits onto a new base for a linear history."),
    "networking": ("What happens when you type a URL in the browser?",
                   "DNS lookup, TCP (and TLS) handshake, HTTP request, server response, rendering."),
    "iot": ("How does MQTT work and why is it used in IoT?",
            "Publish/subscribe via a broker; lightweight, low bandwidth, good for constrained devices."),
}
HR = [
    ("Tell me about yourself.", "Keep it to 60–90 seconds: education, key project, skills, why this role."),
    ("Explain your best project.", "Problem, your approach, tech used and why, result, what you'd improve."),
    ("Why should we hire you?", "Match 2–3 of your strengths to the job's needs with proof from projects."),
    ("Where do you see yourself in 5 years?", "Growing in the role, deeper skills, taking ownership; stay realistic."),
]


def generate_questions(role: str, skills: list[str], missing: list[str]) -> dict:
    prompt = (
        f"You are a campus placement interviewer in India. Create 8 interview questions for a fresher "
        f"applying as '{role}'. Candidate skills: {', '.join(skills) or 'not given'}. "
        f"Weak areas: {', '.join(missing) or 'none'}. Mix: 5 technical (based on skills), "
        f"1 on weak areas, 2 HR. Give a short model answer hint (1-2 sentences) for each. "
        'Return JSON: {"questions": [{"type": "Technical|HR", "question": "", "hint": ""}]}'
    )
    data = ask_json(prompt)
    if isinstance(data, dict) and isinstance(data.get("questions"), list) and data["questions"]:
        return {"source": "ai", "questions": data["questions"][:10]}

    qs = [{"type": "Technical", "question": q, "hint": h}
          for s, (q, h) in BANK.items() if s in [x.lower() for x in skills]][:6]
    if len(qs) < 4:
        qs += [{"type": "Technical", "question": q, "hint": h}
               for s, (q, h) in BANK.items() if s in ("oop", "sql", "data structures", "git")
               and all(q != x["question"] for x in qs)]
    qs += [{"type": "HR", "question": q, "hint": h} for q, h in HR]
    return {"source": "rule-based", "questions": qs[:10]}
