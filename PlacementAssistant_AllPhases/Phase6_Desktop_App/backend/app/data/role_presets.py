"""20 job-role keyword presets used for ATS scoring and skill gap analysis."""

ROLE_PRESETS = {
    "Software Engineer": {
        "required": ["data structures", "algorithms", "oop", "git", "sql", "python", "java", "c++"],
        "nice": ["docker", "rest api", "linux", "system design", "unit testing"],
    },
    "Frontend Developer": {
        "required": ["html", "css", "javascript", "react", "responsive design", "git"],
        "nice": ["typescript", "tailwind", "next.js", "redux", "figma"],
    },
    "Backend Developer": {
        "required": ["python", "rest api", "sql", "git", "node.js", "database design"],
        "nice": ["fastapi", "django", "docker", "redis", "microservices", "aws"],
    },
    "Full Stack Developer": {
        "required": ["html", "css", "javascript", "react", "node.js", "sql", "rest api", "git"],
        "nice": ["typescript", "mongodb", "docker", "aws", "express"],
    },
    "Data Scientist": {
        "required": ["python", "machine learning", "statistics", "pandas", "numpy", "sql"],
        "nice": ["scikit-learn", "tensorflow", "pytorch", "data visualization", "nlp"],
    },
    "Data Analyst": {
        "required": ["sql", "excel", "python", "data visualization", "statistics"],
        "nice": ["power bi", "tableau", "pandas", "r"],
    },
    "ML Engineer": {
        "required": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "git"],
        "nice": ["mlops", "docker", "aws", "scikit-learn", "kubernetes"],
    },
    "AI/GenAI Engineer": {
        "required": ["python", "llm", "prompt engineering", "machine learning", "rest api"],
        "nice": ["langchain", "rag", "vector database", "hugging face", "fastapi"],
    },
    "DevOps Engineer": {
        "required": ["linux", "docker", "kubernetes", "ci/cd", "git", "aws"],
        "nice": ["terraform", "jenkins", "ansible", "bash", "monitoring"],
    },
    "Cloud Engineer": {
        "required": ["aws", "azure", "linux", "networking", "docker"],
        "nice": ["terraform", "kubernetes", "gcp", "python", "bash"],
    },
    "Cybersecurity Analyst": {
        "required": ["networking", "linux", "wireshark", "firewalls", "security"],
        "nice": ["penetration testing", "siem", "python", "cryptography", "owasp"],
    },
    "Android Developer": {
        "required": ["kotlin", "java", "android", "git", "rest api"],
        "nice": ["jetpack compose", "firebase", "mvvm", "sqlite"],
    },
    "iOS Developer": {
        "required": ["swift", "ios", "xcode", "git", "rest api"],
        "nice": ["swiftui", "firebase", "core data"],
    },
    "QA/Test Engineer": {
        "required": ["manual testing", "test cases", "selenium", "sql", "bug tracking"],
        "nice": ["automation testing", "python", "java", "postman", "jira"],
    },
    "Database Administrator": {
        "required": ["sql", "mysql", "postgresql", "database design", "backup"],
        "nice": ["nosql", "mongodb", "performance tuning", "linux"],
    },
    "IoT Engineer": {
        "required": ["iot", "c", "c++", "python", "embedded systems", "sensors"],
        "nice": ["node-red", "mqtt", "arduino", "raspberry pi", "ibm watson iot"],
    },
    "Bioinformatics Analyst": {
        "required": ["python", "bioinformatics", "genomics", "statistics", "r"],
        "nice": ["biopython", "blast", "machine learning", "linux", "sql"],
    },
    "Business Analyst": {
        "required": ["excel", "sql", "requirements gathering", "communication", "data visualization"],
        "nice": ["power bi", "tableau", "jira", "agile"],
    },
    "Financial Analyst": {
        "required": ["excel", "financial modelling", "accounting", "valuation", "statistics"],
        "nice": ["python", "sql", "power bi", "equity research"],
    },
    "UI/UX Designer": {
        "required": ["figma", "wireframing", "prototyping", "user research", "ui design"],
        "nice": ["adobe xd", "html", "css", "design systems"],
    },
}
