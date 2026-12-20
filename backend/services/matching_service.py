import os
import re
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "..", "ml", "saved_models")

vectorizer = joblib.load(os.path.join(MODEL_DIR, "tfidf_vectorizer.joblib"))
calibrator = joblib.load(os.path.join(MODEL_DIR, "score_calibrator.joblib"))


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def match_resume(resume_text, job_description):
    vectors = vectorizer.transform([
        clean_text(resume_text),
        clean_text(job_description),
    ])

    raw_similarity = float(vectors[0].multiply(vectors[1]).sum()) * 100
    calibrated = float(calibrator.predict([raw_similarity])[0])

    return {
        "match_score": round(calibrated, 2),
        "raw_similarity": round(raw_similarity, 2),
    }