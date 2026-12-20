import json
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCAB_PATH = os.path.join(
    BASE_DIR, "..", "ml", "saved_models", "skills_vocab.json"
)

with open(VOCAB_PATH, encoding="utf-8") as f:
    DATASET_SKILLS = set(json.load(f))

# Extra technical skills missing from the dataset vocabulary
EXTRA_SKILLS = {
    "redux", "next.js", "vue", "angular", "express", "express.js",
    "bootstrap", "sass", "webpack", "graphql", "jquery", "kotlin",
    "swift", "flutter", "react native", "c#", "laravel", "jira",
    "agile", "scrum", "kubernetes", "postman", "jest", "cypress",
    "power bi", "tableau", "excel", "opencv", "keras", "hugging face",
    "selenium", "rest api", "typescript", "tailwind css",
}

# Generic words that are not real skills
STOPWORDS = {
    "academic", "ambitious", "commitment", "dedication", "determination",
    "development", "dynamic", "education", "energy", "engineering",
    "english", "highly motivated", "initiative", "internet", "motivated",
    "office", "positive", "positive attitude", "professional", "project",
    "quick learner", "strong communication", "strong work ethic",
    "technology", "website", "work ethic", "designing", "volunteering",
}

SKILLS = sorted((DATASET_SKILLS | EXTRA_SKILLS) - STOPWORDS)

# Short names people commonly write
ALIASES = {
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "nextjs": "next.js",
    "tailwind": "tailwind css",
    "ml": "machine learning",
}


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def build_pattern(phrase):
    return re.compile(
        r"(?<![a-z0-9+#.])" + re.escape(phrase) + r"(?![a-z0-9+#])"
    )


PATTERNS = [(skill, build_pattern(skill)) for skill in SKILLS]
PATTERNS += [(canon, build_pattern(alias)) for alias, canon in ALIASES.items()]


def extract_skills(text):
    cleaned = clean_text(text)

    matches = []
    for skill, pattern in PATTERNS:
        for m in pattern.finditer(cleaned):
            matches.append((m.start(), m.end(), skill))

    # Drop a match if it sits inside a longer match
    # (e.g. "rest" and "api" inside "rest api")
    found = set()
    for start, end, skill in matches:
        inside_longer = any(
            s <= start and end <= e and (e - s) > (end - start)
            for s, e, _ in matches
        )
        if not inside_longer:
            found.add(skill)

    return sorted(found)


def analyze_skills(resume_text, job_description):
    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_description))

    matched = sorted(job_skills & resume_skills)
    missing = sorted(job_skills - resume_skills)
    extra = sorted(resume_skills - job_skills)

    if job_skills:
        percent = round(len(matched) / len(job_skills) * 100, 1)
    else:
        percent = None

    return {
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(job_skills),
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "skill_match_percent": percent,
    }