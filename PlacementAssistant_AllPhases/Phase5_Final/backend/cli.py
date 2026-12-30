"""Phase 1 - Command-line test of the core engine.
Usage:  python cli.py "path\to\resume.pdf" [--role "Data Scientist"]"""
import argparse

from app.data.role_presets import ROLE_PRESETS
from app.services.ats_engine import score_resume
from app.services.resume_parser import parse_resume
from app.services.skill_gap import analyze_gap


def main():
    ap = argparse.ArgumentParser(description="AI Campus Placement Assistant - Phase 1")
    ap.add_argument("resume", help="path to resume PDF")
    ap.add_argument("--role", choices=list(ROLE_PRESETS), default=None,
                    help="job role (leave empty to auto-detect)")
    args = ap.parse_args()

    parsed = parse_resume(args.resume)
    if parsed["word_count"] < 30:
        print("No text found. Use a text-based PDF, not a scanned image.")
        return
    ats = score_resume(parsed, args.role)
    gap = analyze_gap(parsed["raw_text"], ats["role"])

    line = "-" * 50
    print(f"\n{line}\nRESUME")
    print(f"Name: {parsed['name']}\nEmail: {parsed['email']}\nPhone: {parsed['phone']}")
    print(f"LinkedIn: {parsed['linkedin']}\nGitHub: {parsed['github']}")
    print(f"Sections: {', '.join(s for s in parsed['sections'] if s != 'header')}")

    print(f"{line}\nATS REPORT")
    print(f"Role: {ats['role']}{' (auto-detected)' if not args.role else ''}")
    print(f"ATS Score: {ats['score']}/100   Skill match: {ats['match_percent']}%")
    maxes = {"keywords": 50, "sections": 20, "contact": 10, "action_verbs": 10, "length": 10}
    for k, v in ats["breakdown"].items():
        print(f"  {k:<14}{v}/{maxes[k]}")

    print(f"{line}\nSKILL GAP")
    print(f"Have:        {', '.join(gap['have']) or '-'}")
    print(f"Learn first: {', '.join(gap['learn_first']) or '-'}")
    print(f"Learn next:  {', '.join(gap['learn_next']) or '-'}")
    print(f"Readiness:   {gap['readiness_percent']}% ({gap['coverage']} skills)")

    print(f"{line}\nTIPS")
    for t in ats["tips"] or ["Resume covers the basics well."]:
        print(f"  - {t}")
    print(line)


if __name__ == "__main__":
    main()
