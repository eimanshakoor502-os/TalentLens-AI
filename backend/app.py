import os

from flask import Flask, jsonify
from flask_cors import CORS
from routes.resume_routes import resume_bp
from routes.recommend_routes import recommend_bp
from routes.analytics_routes import analytics_bp
from database.db import init_db

app = Flask(__name__)

# Local development plus the deployed frontend (set FRONTEND_URL on the server)
allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
frontend_url = os.environ.get("FRONTEND_URL", "")
for origin in frontend_url.split(","):
    origin = origin.strip().rstrip("/")
    if origin:
        allowed_origins.append(origin)

CORS(app, origins=allowed_origins)

app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024  # 30 MB total

init_db()

app.register_blueprint(resume_bp, url_prefix="/api/resumes")
app.register_blueprint(recommend_bp, url_prefix="/api/resumes")
app.register_blueprint(analytics_bp, url_prefix="/api")


@app.route("/")
def home():
    return jsonify({
        "project": "TalentLens AI",
        "status": "Backend running successfully"
    })


@app.route("/api/health")
def health():
    return jsonify({
        "success": True,
        "message": "TalentLens AI API is working"
    })


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": "Upload too large. Maximum total size is 30 MB."
    }), 413


if __name__ == "__main__":
    app.run(debug=True, port=5000)