import re
import joblib
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

DATASET = "dataset/resume_job_fit.csv"
VECTORIZER_PATH = "saved_models/tfidf_vectorizer.joblib"
CALIBRATOR_PATH = "saved_models/score_calibrator.joblib"


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


df = pd.read_csv(DATASET)
df["resume_clean"] = df["resume_text"].apply(clean_text)
df["job_clean"] = df["job_text"].apply(clean_text)

# Same split as train.py (same random_state)
train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)

vectorizer = joblib.load(VECTORIZER_PATH)


def raw_scores(frame):
    resumes = vectorizer.transform(frame["resume_clean"])
    jobs = vectorizer.transform(frame["job_clean"])
    return np.asarray(resumes.multiply(jobs).sum(axis=1)).ravel() * 100


train_raw = raw_scores(train_df)
test_raw = raw_scores(test_df)

calibrator = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=100)
calibrator.fit(train_raw, train_df["ai_match_score"])

predicted = calibrator.predict(test_raw)
actual = test_df["ai_match_score"].to_numpy()

mae = mean_absolute_error(actual, predicted)
baseline_mae = mean_absolute_error(
    actual, np.full_like(actual, train_df["ai_match_score"].mean())
)

print("--- Calibration results (test set) ---")
print("MAE after calibration     :", round(mae, 2))
print("MAE if always predicting average:", round(baseline_mae, 2))
print("Raw score example  :", round(test_raw[0], 2))
print("Calibrated example :", round(float(predicted[0]), 2))
print("Reference example  :", round(float(actual[0]), 2))

joblib.dump(calibrator, CALIBRATOR_PATH)
print("\nCalibrator saved to:", CALIBRATOR_PATH)