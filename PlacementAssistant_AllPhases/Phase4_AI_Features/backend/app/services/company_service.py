"""Company lookup: local knowledge base (name match + TF-IDF retrieval), Gemini for any other company."""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.llm_service import ai_available, ask_json

_KB = json.loads((Path(__file__).resolve().parents[1] / "data" / "companies.json").read_text(encoding="utf-8"))


def _doc(c: dict) -> str:
    # Only values, no field labels: labels are identical in every doc and dilute TF-IDF signal.
    parts = [c["name"]] * 3 + c["aliases"] * 2 + [c["type"], c["hiring_exam"]] + c["fresher_roles"]
    return " ".join(parts).lower()


_vectorizer = TfidfVectorizer(ngram_range=(1, 2))
_matrix = _vectorizer.fit_transform([_doc(c) for c in _KB])


def _local_match(query: str):
    q = query.lower().strip()
    for c in _KB:  # 1. exact name / alias
        if q == c["name"].lower() or q in c["aliases"]:
            return c
    sims = cosine_similarity(_vectorizer.transform([q]), _matrix)[0]  # 2. TF-IDF
    best = sims.argmax()
    return _KB[best] if sims[best] >= 0.35 else None


def lookup_company(name: str, cache_get=None, cache_set=None) -> dict:
    local = _local_match(name)
    if local:
        return {"source": "knowledge base", **{k: v for k, v in local.items() if k != "aliases"}}

    if cache_get and (cached := cache_get(name)):
        return {"source": "ai (cached)", **cached}

    prompt = (
        f"Give campus placement information about the company '{name}' for Indian engineering freshers. "
        "Be factual; if unsure of a detail, write 'Not publicly clear'. "
        "Only if no such company exists at all, return {\"name\": \"\"}. "
        'Return JSON: {"name": "", "type": "", "headquarters": "", "hiring_exam": "", '
        '"process": [""], "fresher_roles": [""], "focus_skills": [""], "tips": ""}'
    )
    data = ask_json(prompt)
    if isinstance(data, dict) and data.get("name"):
        if cache_set:
            cache_set(name, data)
        return {"source": "ai", **data}
    print(f"[Company] AI gave no usable answer for '{name}': {str(data)[:150]}")
    if not ai_available():
        msg = "AI is off. Add GROQ_API_KEY (or GEMINI_API_KEY) in backend/.env to look up any company."
    else:
        msg = f"AI could not find details for '{name}'. Check the spelling, or see the uvicorn terminal for the error."
    return {"source": "none", "name": name, "error": msg}
