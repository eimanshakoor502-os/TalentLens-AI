import json
import os

import numpy as np

from services.matching_service import vectorizer, calibrator, clean_text
from services.skill_extractor import build_pattern

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(
    BASE_DIR, "..", "ml", "saved_models", "job_catalog.json"
)

with open(CATALOG_PATH, encoding="utf-8") as f:
    CATALOG = json.load(f)

# Vectorize all catalog jobs once when the server starts
CATALOG_MATRIX = vectorizer.transform(
    [clean_text(job["text"]) for job in CATALOG]
)


def recommend_jobs(resume_text, top_n=6):
    cleaned = clean_text(resume_text)
    resume_vector = vectorizer.transform([cleaned])

    # TF-IDF vectors are normalised, so the dot product is cosine similarity
    raw = CATALOG_MATRIX.dot(resume_vector.T).toarray().ravel() * 100
    calibrated = calibrator.predict(raw)

    best = np.argsort(raw)[::-1][:top_n]

    recommendations = []
    for index in best:
        job = CATALOG[int(index)]

        matched = []
        missing = []
        for skill in job["skills"]:
            if build_pattern(skill).search(cleaned):
                matched.append(skill)
            else:
                missing.append(skill)

        recommendations.append({
            "title": job["title"],
            "category": job["category"],
            "match_score": round(float(calibrated[index]), 1),
            "matched_skills": matched,
            "missing_skills": missing[:6],
        })

    return recommendations