import ast
import json
import re

import joblib
import pandas as pd
from scipy import sparse

DATASET = "dataset/resume_job_fit.csv"
VECTORIZER_PATH = "saved_models/tfidf_vectorizer.joblib"
CATALOG_PATH = "saved_models/job_catalog.json"
MATRIX_PATH = "saved_models/job_matrix.npz"


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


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

# Vectorize once here so the server never needs the job texts
vectorizer = joblib.load(VECTORIZER_PATH)
matrix = vectorizer.transform([clean_text(j["text"]) for j in jobs])
sparse.save_npz(MATRIX_PATH, matrix)

public_jobs = [
    {"title": j["title"], "category": j["category"], "skills": j["skills"]}
    for j in jobs
]
with open(CATALOG_PATH, "w", encoding="utf-8") as f:
    json.dump(public_jobs, f)

print("Unique jobs in catalog:", len(jobs))
print("Matrix shape:", matrix.shape)