"""AI wrapper: Groq first (if GROQ_API_KEY set), then Gemini (if GEMINI_API_KEY set).
Every provider has retry + model fallback. Returns None on any failure so callers
can use rule-based fallbacks."""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", encoding="utf-8-sig")  # backend/.env (utf-8-sig handles Windows BOM)

try:
    from google import genai
    from google.genai import errors, types
except ImportError:  # Gemini SDK not installed -> Groq / rule-based still work
    genai = None


def _key(name: str):
    k = os.getenv(name, "").strip()
    return k if k and k != "YOUR_KEY" else None


# ------------------------------------------------------------------ Groq
GROQ_URL = "https://api.groq.com/openai/v1"
GROQ_PREFERRED = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile",
                  "openai/gpt-oss-20b", "llama-3.1-8b-instant"]
_groq_models = None


def _groq_call(path: str, payload: dict | None = None, timeout: int = 30) -> dict:
    req = urllib.request.Request(
        GROQ_URL + path,
        data=json.dumps(payload).encode() if payload else None,
        method="POST" if payload else "GET",
        headers={"Authorization": f"Bearer {_key('GROQ_API_KEY')}",
                 "Content-Type": "application/json",
                 "User-Agent": "PlacementAssistant/1.0"},  # default Python UA gets blocked
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _groq_model_list() -> list[str]:
    """Ask Groq which models are live, keep our preferred ones (models get retired over time)."""
    global _groq_models
    if _groq_models is None:
        try:
            live = {m["id"] for m in _groq_call("/models", timeout=10)["data"]}
            skip = ("whisper", "guard", "tts", "orpheus", "playai", "compound")
            _groq_models = ([m for m in GROQ_PREFERRED if m in live]
                            or sorted(m for m in live if not any(s in m for s in skip))[:3])
            print(f"[Groq] using models: {_groq_models}")
        except Exception as e:
            print(f"[Groq] model list failed ({e}); using defaults")
            _groq_models = GROQ_PREFERRED
    return _groq_models


def _ask_groq(prompt: str):
    if not _key("GROQ_API_KEY"):
        return None
    for model in _groq_model_list():
        for attempt in range(2):
            try:
                data = _groq_call("/chat/completions", {
                    "model": model,
                    "temperature": 0.4,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": "Reply with valid JSON only."},
                        {"role": "user", "content": prompt},
                    ],
                })
                return json.loads(data["choices"][0]["message"]["content"])
            except urllib.error.HTTPError as e:
                print(f"[Groq] {model} error {e.code}")
                if e.code in (401, 403):
                    return None            # bad key -> go to Gemini
                if e.code == 503 and attempt == 0:
                    time.sleep(2)
                    continue
                break                      # 429 / 400 / 404 / 5xx -> next model
            except (json.JSONDecodeError, KeyError, IndexError, TypeError) as e:
                print(f"[Groq] {model} bad JSON: {e}")
                break
            except Exception as e:         # network down etc.
                print(f"[Groq] failed: {e}")
                return None
    return None


# ---------------------------------------------------------------- Gemini
GEMINI_MODELS = ["gemini-flash-latest", "gemini-2.5-flash"]
_gemini_client = None


def _get_gemini():
    global _gemini_client
    if genai is None or not _key("GEMINI_API_KEY"):
        return None
    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=_key("GEMINI_API_KEY"))
    return _gemini_client


def _clean(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text[4:] if text.lower().startswith("json") else text
    return text.strip()


def _ask_gemini(prompt: str):
    client = _get_gemini()
    if client is None:
        return None
    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.4)
    for model in GEMINI_MODELS:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=model, contents=prompt, config=config)
                return json.loads(_clean(resp.text or ""))
            except errors.APIError as e:
                code = getattr(e, "code", None)
                print(f"[Gemini] {model} error {code}: {str(e)[:120]}")
                if code == 503 and attempt == 0:
                    time.sleep(2)
                    continue
                if code in (429, 503, 404):
                    break
                return None
            except (json.JSONDecodeError, ValueError) as e:
                print(f"[Gemini] {model} bad JSON: {e}")
                break
            except Exception as e:
                print(f"[Gemini] {model} failed: {e}")
                return None
    return None


# ---------------------------------------------------------------- Public
def ai_provider() -> str | None:
    names = [n for n, ok in (("Groq", _key("GROQ_API_KEY")), ("Gemini", _get_gemini())) if ok]
    return " + ".join(names) or None


def ai_available() -> bool:
    return ai_provider() is not None


def ask_json(prompt: str):
    """Groq first, then Gemini. Returns parsed JSON (dict) or None."""
    result = _ask_groq(prompt)
    return result if result is not None else _ask_gemini(prompt)
