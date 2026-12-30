"""Whole-word skill matching with aliases (avoids 'C' matching inside 'Cloud' or 'C++')."""
import re

ALIASES = {
    "javascript": ["javascript", "js", "es6"],
    "typescript": ["typescript", "ts"],
    "node.js": ["node.js", "nodejs", "node"],
    "react": ["react", "react.js", "reactjs"],
    "next.js": ["next.js", "nextjs"],
    "c++": ["c++", "cpp"],
    "oop": ["oop", "object oriented", "object-oriented"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning", "dl", "neural network", "neural networks"],
    "nlp": ["nlp", "natural language processing"],
    "llm": ["llm", "llms", "large language model", "large language models", "gemini", "gpt"],
    "rest api": ["rest api", "rest apis", "restful", "api development"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration"],
    "aws": ["aws", "amazon web services"],
    "gcp": ["gcp", "google cloud"],
    "sql": ["sql", "mysql", "postgresql", "sqlite"],
    "nosql": ["nosql", "mongodb", "firebase"],
    "postgresql": ["postgresql", "postgres"],
    "data structures": ["data structures", "dsa"],
    "algorithms": ["algorithms", "dsa"],
    "financial modelling": ["financial modelling", "financial modeling"],
    "data visualization": ["data visualization", "data visualisation", "matplotlib", "seaborn", "power bi", "tableau"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "ibm watson iot": ["ibm watson iot", "watson iot"],
}

# Short skills that are also common letters/words: match case-sensitively only.
CASE_SENSITIVE = {"c": "C", "r": "R", "go": "Go"}

_BOUNDARY_L = r"(?<![A-Za-z0-9+#])"
_BOUNDARY_R = r"(?![A-Za-z0-9+#])"


def _pattern(term: str, case_sensitive: bool) -> re.Pattern:
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.compile(_BOUNDARY_L + re.escape(term) + _BOUNDARY_R, flags)


def has_skill(text: str, skill: str) -> bool:
    key = skill.lower()
    if key in CASE_SENSITIVE:
        return bool(_pattern(CASE_SENSITIVE[key], True).search(text))
    for term in ALIASES.get(key, [key]):
        if _pattern(term, False).search(text):
            return True
    return False


def match_skills(text: str, skills: list[str]) -> tuple[list[str], list[str]]:
    matched = [s for s in skills if has_skill(text, s)]
    missing = [s for s in skills if s not in matched]
    return matched, missing
