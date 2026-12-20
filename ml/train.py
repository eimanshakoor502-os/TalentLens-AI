import re
import joblib
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

DATASET = "dataset/resume_job_fit.csv"
MODEL_PATH = "saved_models/tfidf_vectorizer.joblib"


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# 1. Load data
df = pd.read_csv(DATASET)
print("Dataset loaded:", df.shape)

for col in ["resume_text", "job_text", "ai_match_score"]:
    if col not in df.columns:
        raise ValueError(f"Missing column: {col}")

# 2. Clean text
df["resume_clean"] = df["resume_text"].apply(clean_text)
df["job_clean"] = df["job_text"].apply(clean_text)

# 3. Train / test split
train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
print("Train rows:", len(train_df), "| Test rows:", len(test_df))

# 4. Fit TF-IDF only on training documents
train_docs = train_df["resume_clean"].tolist() + train_df["job_clean"].tolist()

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=20000,
    ngram_range=(1, 2),
    min_df=2,
)
vectorizer.fit(train_docs)
print("Vocabulary size:", len(vectorizer.vocabulary_))

# 5. Score test pairs (TF-IDF vectors are L2-normalised, so
#    the dot product of two rows equals their cosine similarity)
resume_vecs = vectorizer.transform(test_df["resume_clean"])
job_vecs = vectorizer.transform(test_df["job_clean"])

scores = np.asarray(resume_vecs.multiply(job_vecs).sum(axis=1)).ravel() * 100
reference = test_df["ai_match_score"].to_numpy()

# 6. Evaluation
print("\n--- Evaluation on test set ---")
print("Pearson correlation  :", round(pearsonr(scores, reference)[0], 3))
print("Spearman correlation :", round(spearmanr(scores, reference)[0], 3))

# Real pairs vs random pairs
rng = np.random.default_rng(42)
shuffled_jobs = job_vecs[rng.permutation(job_vecs.shape[0])]
random_scores = np.asarray(resume_vecs.multiply(shuffled_jobs).sum(axis=1)).ravel() * 100

print("Average score, real pairs  :", round(scores.mean(), 2))
print("Average score, random pairs:", round(random_scores.mean(), 2))

# 7. Save vectorizer
joblib.dump(vectorizer, MODEL_PATH)
print("\nModel saved to:", MODEL_PATH)