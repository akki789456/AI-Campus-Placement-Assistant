"""Resume bullet rewriter: weak lines -> strong, ATS-friendly bullets.
AI rewrites when available; otherwise rule-based verb upgrades + tips."""
import re

from app.services.llm_service import ask_json

ACTION_VERBS = ("developed", "built", "designed", "implemented", "created", "led", "optimized", "improved",
                "automated", "deployed", "analyzed", "integrated", "reduced", "increased", "engineered",
                "configured", "tested", "migrated", "launched", "trained", "supported", "contributed")

WEAK_STARTS = [
    (r"^(i\s+)?(worked on|working on|work on)\b", "Developed"),
    (r"^(i\s+)?(made|make)\b", "Built"),
    (r"^(i\s+)?(did|do|done)\b", "Completed"),
    (r"^(i\s+)?(helped|help)( with| in| to)?\b", "Supported"),
    (r"^(i\s+)?(was\s+)?responsible for\b", "Led"),
    (r"^(i\s+)?(used|use|using)\b", "Applied"),
    (r"^(i\s+)?(learned|learnt|learn)\b", "Gained hands-on experience in"),
    (r"^(i\s+)?(was\s+)?(part of|participated in)\b", "Contributed to"),
    (r"^(i\s+)?(handled|handle)\b", "Managed"),
    (r"^(i\s+)?(wrote|write)\b", "Wrote"),
]


def resume_lines(parsed: dict, limit: int = 10) -> list[str]:
    """Candidate bullet lines from Projects and Experience.
    PDF text wraps long bullets onto new lines, so lines starting lowercase are joined back first,
    then split into sentences."""
    out = []
    for sec in ("projects", "experience"):
        merged = []
        for raw in parsed["sections"].get(sec, "").splitlines():
            line = re.sub(r"^[\s•\-\*–●▪·]+", "", raw).strip()
            if not line:
                continue
            if merged and (line[0].islower() or not re.search(r"[.!?:]$", merged[-1]) and line[0].islower()):
                merged[-1] += " " + line
            else:
                merged.append(line)
        for block in merged:
            for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z])", block):
                sent = sent.strip()
                if 5 <= len(sent.split()) <= 40 and sent not in out:
                    out.append(sent)
    return out[:limit]


def _rule_rewrite(line: str) -> dict:
    text = re.sub(r"^[\s•\-\*–●▪·]+", "", line).strip().rstrip(".")
    changed = False
    for pattern, verb in WEAK_STARTS:
        new = re.sub(pattern, verb, text, count=1, flags=re.I)
        if new != text:
            text, changed = new, True
            break
    text = text[:1].upper() + text[1:]
    tips = []
    if changed:
        tips.append("Replaced a weak opening with a strong action verb.")
    elif not text.lower().startswith(ACTION_VERBS):
        tips.append("Start with an action verb such as Built, Developed or Designed.")
    if not re.search(r"\d", text):
        tips.append("Add a number if you have one (users, %, time saved, accuracy).")
    if len(text.split()) > 28:
        tips.append("Shorten to one line (about 15-25 words).")
    return {"original": line, "improved": text, "why": " ".join(tips) or "Already strong. Keep it."}


def rewrite_bullets(lines: list[str], role: str) -> dict:
    lines = [l.strip() for l in lines if l.strip()][:10]
    if not lines:
        return {"source": "none", "bullets": []}
    numbered = "\n".join(f"{i + 1}. {l}" for i, l in enumerate(lines))
    prompt = (
        f"Rewrite each resume bullet for an Indian engineering fresher applying as '{role}'. Rules: start with a "
        "strong action verb, mention the technology used, keep it truthful, 12-25 words, one line. "
        "Never invent numbers; if a metric would help, add a placeholder like [X%] or [N users]. "
        "Give a short reason for each change.\n"
        'Return JSON: {"bullets": [{"original": "", "improved": "", "why": ""}]} in the same order.\n\n'
        f"BULLETS:\n{numbered}"
    )
    data = ask_json(prompt)
    if isinstance(data, dict) and isinstance(data.get("bullets"), list) and len(data["bullets"]) >= 1:
        out = []
        for i, b in enumerate(data["bullets"][:len(lines)]):
            if isinstance(b, dict) and b.get("improved"):
                out.append({"original": lines[i] if i < len(lines) else str(b.get("original", "")),
                            "improved": str(b["improved"]), "why": str(b.get("why", ""))})
        if out:
            return {"source": "ai", "bullets": out}
    return {"source": "rule-based", "bullets": [_rule_rewrite(l) for l in lines]}
