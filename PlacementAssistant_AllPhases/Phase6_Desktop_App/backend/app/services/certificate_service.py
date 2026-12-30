"""Certificate suggestions: preset map first, AI (Groq/Gemini) for unmapped skills."""
from app.data.certificates import CERTIFICATES
from app.services.llm_service import ask_json


def suggest_certificates(skills: list[str], role: str, limit: int = 6) -> list[dict]:
    results, unmapped, seen = [], [], set()
    for skill in skills:
        certs = CERTIFICATES.get(skill.lower())
        if not certs:
            unmapped.append(skill)
            continue
        for name, provider, cost in certs:
            if name not in seen:
                seen.add(name)
                results.append({"skill": skill, "name": name, "provider": provider,
                                "cost": cost, "source": "preset"})

    if unmapped and len(results) < limit:
        prompt = (
            f"Suggest one well-known, real certification or course for each skill, "
            f"for an Indian engineering fresher targeting the role '{role}'. "
            f"Skills: {', '.join(unmapped)}. Prefer free options (NPTEL, freeCodeCamp, Coursera audit). "
            'Return JSON: {"certificates": [{"skill": "", "name": "", "provider": "", "cost": ""}]}'
        )
        data = ask_json(prompt)
        if isinstance(data, dict):
            data = data.get("certificates")
        if isinstance(data, list):
            for c in data:
                if isinstance(c, dict) and c.get("name") and c["name"] not in seen:
                    seen.add(c["name"])
                    results.append({**{k: str(c.get(k, "")) for k in ("skill", "name", "provider", "cost")},
                                    "source": "ai"})
    return results[:limit]
