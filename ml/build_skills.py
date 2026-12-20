import ast
import json
from collections import Counter

import pandas as pd

DATASET = "dataset/resume_job_fit.csv"
OUTPUT = "saved_models/skills_vocab.json"
MIN_COUNT = 5

EXTRA_SKILLS = [
    "python", "java", "javascript", "typescript", "react", "node.js",
    "flask", "django", "sql", "mysql", "postgresql", "sqlite", "mongodb",
    "firebase", "supabase", "html", "css", "tailwind css", "git", "github",
    "machine learning", "deep learning", "nlp", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "rest api", "docker", "aws",
    "linux", "c++", "php", "wordpress", "seo", "digital marketing",
    "graphic designing", "ms office", "data analysis", "communication",
    "teamwork", "problem solving", "time management", "figma",
    "bootstrap", "vite", "express", "api",
]


def parse_list(value):
    try:
        items = ast.literal_eval(value)
        return [str(i).strip().lower() for i in items]
    except Exception:
        return []


df = pd.read_csv(DATASET)

counter = Counter()
for column in ["job_required_skills", "resume_skill_list"]:
    for value in df[column]:
        counter.update(set(parse_list(value)))

skills = {
    skill for skill, count in counter.items()
    if count >= MIN_COUNT and 2 <= len(skill) <= 40
}
skills.update(EXTRA_SKILLS)

skills = sorted(skills)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(skills, f, indent=2)

print("Total skills in vocabulary:", len(skills))
print("Sample:", skills[:15])