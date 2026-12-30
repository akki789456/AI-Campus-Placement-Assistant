"""Skill gap analysis: what to learn next, in priority order."""
from app.data.role_presets import ROLE_PRESETS
from app.services.skill_matcher import match_skills


def analyze_gap(text: str, role: str) -> dict:
    preset = ROLE_PRESETS[role]
    have_req, miss_req = match_skills(text, preset["required"])
    have_nice, miss_nice = match_skills(text, preset["nice"])
    total = len(preset["required"]) + len(preset["nice"])
    readiness = round(100 * (2 * len(have_req) + len(have_nice)) /
                      (2 * len(preset["required"]) + len(preset["nice"])))
    return {
        "role": role,
        "readiness_percent": readiness,
        "have": have_req + have_nice,
        "learn_first": miss_req,   # high priority
        "learn_next": miss_nice,   # medium priority
        "coverage": f"{len(have_req) + len(have_nice)}/{total}",
    }
