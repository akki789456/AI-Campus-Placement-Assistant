"""Extract text, contact info and sections from a resume PDF."""
import re
import pdfplumber

SECTION_HEADINGS = {
    "education": ["education", "academic", "qualification"],
    "experience": ["experience", "internship", "work history", "employment"],
    "projects": ["projects", "project work"],
    "skills": ["skills", "technical skills", "tech stack"],
    "certifications": ["certifications", "certificates", "courses"],
    "achievements": ["achievements", "awards", "accomplishments"],
    "summary": ["summary", "objective", "profile", "about"],
}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}")
LINKEDIN_RE = re.compile(r"linkedin\.com/in/[\w-]+", re.I)
GITHUB_RE = re.compile(r"github\.com/[\w-]+", re.I)


def extract_text(pdf_path: str) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        pages = [p.extract_text() or "" for p in pdf.pages]
    return "\n".join(pages).strip()


def _detect_heading(line: str) -> str | None:
    clean = re.sub(r"[^a-z ]", "", line.lower()).strip()
    if not clean or len(clean.split()) > 4:
        return None
    for section, keys in SECTION_HEADINGS.items():
        if any(clean.startswith(k) for k in keys):
            return section
    return None


def split_sections(text: str) -> dict[str, str]:
    sections, current = {}, "header"
    for line in text.splitlines():
        heading = _detect_heading(line)
        if heading:
            current = heading
            sections.setdefault(current, "")
            continue
        sections[current] = sections.get(current, "") + line + "\n"
    return {k: v.strip() for k, v in sections.items()}


def parse_resume_text(text: str) -> dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    find = lambda rx: (m.group(0) if (m := rx.search(text)) else None)
    return {
        "name": lines[0] if lines else None,
        "email": find(EMAIL_RE),
        "phone": find(PHONE_RE),
        "linkedin": find(LINKEDIN_RE),
        "github": find(GITHUB_RE),
        "sections": split_sections(text),
        "word_count": len(text.split()),
        "raw_text": text,
    }


def parse_resume(pdf_path: str) -> dict:
    return parse_resume_text(extract_text(pdf_path))
