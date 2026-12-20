import joblib

PATH = "saved_models/tfidf_vectorizer.joblib"

vectorizer = joblib.load(PATH)

# Training leftovers that are not needed for prediction
if hasattr(vectorizer, "stop_words_"):
    vectorizer.stop_words_ = None

joblib.dump(vectorizer, PATH, compress=3)
print("Slim vectorizer saved")