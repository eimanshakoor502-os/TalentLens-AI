import ast
import json
import re

import pandas as pd

DATASET = "dataset/resume_job_fit.csv"
OUTPUT = "saved_models/job_catalog.json"


def parse_list(value):
    try:
        items = ast.literal_eval(value)
        return [str(i).strip().lower() for i in items]
    except Exception:
        return []


def clean_title(line):
    line = re.sub(r"^(job title|position|role)\s*[:\-]\s*", "", line, flags=re.I)
    return line.strip()


df = pd.read_csv(DATASET)

catalog = {}
for _, row in df.iterrows():
    lines = [l.strip() for l in str(row["job_text"]).split("\n") if l.strip()]
    if not lines:
        continue

    title = clean_title(lines[0])
    key = title.lower()

    if not title or len(title) > 80 or key in catalog:
        continue

    catalog[key] = {
        "title": title,
        "category": str(row["category"]).replace("-", " ").title(),
        "skills": parse_list(row["job_required_skills"])[:12],
        "text": str(row["job_text"]),
    }

jobs = list(catalog.values())

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(jobs, f)

print("Unique jobs in catalog:", len(jobs))

categories = pd.Series([j["category"] for j in jobs]).value_counts()
print("\nJobs per category:")
print(categories.to_string())

print("\nSample titles:")
for job in jobs[:8]:
    print("-", job["title"], "|", job["category"])