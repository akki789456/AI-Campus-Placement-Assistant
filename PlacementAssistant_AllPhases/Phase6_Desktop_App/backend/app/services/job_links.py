"""Live job-search links for a role (fresher / internship filters where the site supports them).
No scraping or paid API: each link opens the portal's own search page with the role pre-filled."""
from urllib.parse import quote_plus

SEARCH_TERMS = {
    "AI/GenAI Engineer": "Generative AI Engineer",
    "ML Engineer": "Machine Learning Engineer",
    "QA/Test Engineer": "QA Engineer",
    "UI/UX Designer": "UI UX Designer",
}


def job_links(role: str, location: str = "India") -> dict:
    term = SEARCH_TERMS.get(role, role)
    q = quote_plus(term)
    slug = "-".join(term.lower().replace("/", " ").split())
    return {
        "LinkedIn": f"https://www.linkedin.com/jobs/search/?keywords={q}&location={quote_plus(location)}&f_E=1%2C2",
        "Naukri": f"https://www.naukri.com/{slug}-jobs?experience=0",
        "Internshala": f"https://internshala.com/internships/keywords-{slug}/",
        "Indeed": f"https://in.indeed.com/jobs?q={q}+fresher&l={quote_plus(location)}",
    }
