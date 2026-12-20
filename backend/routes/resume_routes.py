from flask import Blueprint, request, jsonify
from services.pdf_parser import extract_pdf_text
from services.matching_service import match_resume
from services.skill_extractor import analyze_skills, extract_skills
from services.profile_extractor import analyze_profile
from database.db import save_analysis

resume_bp = Blueprint("resume", __name__)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB per file
MAX_FILES = 20


def file_too_large(file):
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    return size > MAX_FILE_SIZE


@resume_bp.route("/match", methods=["POST"])
def match():
    if "resume" not in request.files:
        return jsonify({"success": False, "error": "Resume is required"}), 400

    job_description = request.form.get("job_description", "")
    if not job_description.strip():
        return jsonify({"success": False, "error": "Job description is required"}), 400

    file = request.files["resume"]
    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"success": False, "error": "Only PDF files are supported"}), 400

    if file_too_large(file):
        return jsonify({"success": False, "error": "File too large. Maximum size is 5 MB."}), 400

    try:
        resume_text = extract_pdf_text(file)
        result = match_resume(resume_text, job_description)
        skills = analyze_skills(resume_text, job_description)
        result["skills"] = skills
        result["profile"] = analyze_profile(resume_text, job_description)

        save_analysis(
            file.filename,
            job_description,
            result["match_score"],
            skills["skill_match_percent"],
            skills["matched_skills"],
            skills["missing_skills"],
            "single",
        )

        return jsonify({"success": True, "result": result})
    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 400
    except Exception:
        return jsonify({"success": False, "error": "Server error while analyzing resume"}), 500


@resume_bp.route("/rank", methods=["POST"])
def rank():
    files = request.files.getlist("resumes")
    if not files:
        return jsonify({"success": False, "error": "Upload at least one resume"}), 400

    if len(files) > MAX_FILES:
        return jsonify({"success": False, "error": f"Maximum {MAX_FILES} resumes at a time"}), 400

    job_description = request.form.get("job_description", "")
    if not job_description.strip():
        return jsonify({"success": False, "error": "Job description is required"}), 400

    candidates = []
    failed = []

    for file in files:
        name = file.filename

        if not name.lower().endswith(".pdf"):
            failed.append({"filename": name, "error": "Only PDF files are supported"})
            continue

        if file_too_large(file):
            failed.append({"filename": name, "error": "File larger than 5 MB"})
            continue

        try:
            text = extract_pdf_text(file)
            result = match_resume(text, job_description)
            skills = analyze_skills(text, job_description)
            profile = analyze_profile(text, job_description)

            candidates.append({
                "filename": name,
                "match_score": result["match_score"],
                "skill_match_percent": skills["skill_match_percent"],
                "matched_skills": skills["matched_skills"],
                "missing_skills": skills["missing_skills"],
                "resume_skills_count": len(skills["resume_skills"]),
                "highest_education": profile["education"]["highest_level"],
                "experience_years": profile["experience"]["estimated_years"],
            })

            save_analysis(
                name,
                job_description,
                result["match_score"],
                skills["skill_match_percent"],
                skills["matched_skills"],
                skills["missing_skills"],
                "ranking",
            )
        except ValueError as error:
            failed.append({"filename": name, "error": str(error)})
        except Exception:
            failed.append({"filename": name, "error": "Could not analyze this file"})

    candidates.sort(
        key=lambda c: (c["match_score"], c["skill_match_percent"] or 0),
        reverse=True,
    )
    for position, candidate in enumerate(candidates, start=1):
        candidate["rank"] = position

    return jsonify({
        "success": True,
        "candidates": candidates,
        "failed": failed,
        "job_skills": extract_skills(job_description),
    })