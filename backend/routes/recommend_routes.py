from flask import Blueprint, request, jsonify
from services.pdf_parser import extract_pdf_text
from services.job_recommender import recommend_jobs

recommend_bp = Blueprint("recommend", __name__)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@recommend_bp.route("/recommend", methods=["POST"])
def recommend():
    if "resume" not in request.files:
        return jsonify({"success": False, "error": "Resume is required"}), 400

    file = request.files["resume"]
    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"success": False, "error": "Only PDF files are supported"}), 400

    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({"success": False, "error": "File too large. Maximum size is 5 MB."}), 400

    try:
        text = extract_pdf_text(file)
        return jsonify({
            "success": True,
            "recommendations": recommend_jobs(text),
        })
    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 400
    except Exception:
        return jsonify({"success": False, "error": "Server error while analyzing resume"}), 500