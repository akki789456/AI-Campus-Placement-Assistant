"""Cover letter generator from the analysed resume. AI first, template fallback."""
from app.services.llm_service import ask_json

TONES = {"Formal": "formal and polite", "Friendly": "warm and conversational but professional",
         "Confident": "confident and direct, without exaggeration"}


def _template(parsed: dict, role: str, company: str, skills: list[str]) -> str:
    name = parsed.get("name") or "Your Name"
    picks = skills[:4]
    top = (", ".join(picks[:-1]) + " and " + picks[-1]) if len(picks) > 1 else (picks[0] if picks else "programming and problem solving")
    contact = " | ".join(x for x in (parsed.get("email"), parsed.get("phone")) if x)
    return (
        f"Dear Hiring Team at {company},\n\n"
        f"I am writing to apply for the {role} position at {company}. I am a B.Tech student with hands-on "
        f"experience in {top}, and I would be glad to bring these skills to your team.\n\n"
        "Through my academic projects I have learned to break problems into clear steps, build working "
        "solutions and improve them based on testing and feedback. I enjoy learning new tools quickly and "
        "working with others to deliver results.\n\n"
        f"I am excited about the opportunity to grow at {company} and contribute from day one. "
        "Thank you for considering my application. I would welcome the chance to discuss how I can help your team.\n\n"
        f"Sincerely,\n{name}\n{contact}"
    )


def generate_cover_letter(parsed: dict, role: str, company: str, tone: str, skills: list[str]) -> dict:
    tone_text = TONES.get(tone, TONES["Formal"])
    prompt = (
        f"Write a cover letter for a fresher applying for '{role}' at '{company}'. Tone: {tone_text}. "
        "Use ONLY facts from the resume below; never invent companies, numbers, grades or achievements. "
        "Mention 1-2 real projects from the resume and connect them to the role. 200-260 words, 4 short "
        "paragraphs, sign off with the candidate's name and email from the resume.\n"
        'Return JSON: {"subject": "", "letter": ""}\n\n'
        f"RESUME:\n{parsed['raw_text'][:3500]}"
    )
    data = ask_json(prompt)
    if isinstance(data, dict) and isinstance(data.get("letter"), str) and len(data["letter"].split()) > 80:
        return {"source": "ai", "subject": str(data.get("subject") or f"Application for {role}"),
                "letter": data["letter"].strip()}
    name = parsed.get("name") or "Candidate"
    return {"source": "template", "subject": f"Application for {role} - {name}",
            "letter": _template(parsed, role, company, skills)}
