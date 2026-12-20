import io

FORM = "multipart/form-data"

JOB = (
    "We need a frontend developer with React, JavaScript, CSS and Git "
    "experience."
)

FRONTEND_RESUME = (
    "Frontend developer skilled in React, JavaScript, HTML, CSS, Tailwind CSS "
    "and Git. Bachelor's degree in Information Technology. Built web "
    "applications with React."
)

MECHANIC_RESUME = (
    "Heavy truck mechanic with diesel engine repair, welding and hydraulics "
    "experience in a workshop."
)


def post_match(client, pdf_bytes, filename="cv.pdf", job=JOB):
    data = {
        "resume": (io.BytesIO(pdf_bytes), filename),
        "job_description": job,
    }
    return client.post("/api/resumes/match", data=data, content_type=FORM)


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_match_requires_resume(client):
    response = client.post(
        "/api/resumes/match", data={"job_description": JOB}, content_type=FORM
    )
    assert response.status_code == 400


def test_match_requires_job_description(client, make_pdf):
    data = {
        "resume": (io.BytesIO(make_pdf(FRONTEND_RESUME)), "cv.pdf"),
        "job_description": "   ",
    }
    response = client.post("/api/resumes/match", data=data, content_type=FORM)
    assert response.status_code == 400


def test_match_rejects_non_pdf(client):
    response = post_match(client, b"hello", filename="notes.txt")
    assert response.status_code == 400
    assert "PDF" in response.get_json()["error"]


def test_match_rejects_corrupted_pdf(client):
    response = post_match(client, b"this is not a real pdf", filename="fake.pdf")
    assert response.status_code == 400


def test_match_rejects_pdf_without_text(client, make_pdf):
    response = post_match(client, make_pdf(""))
    assert response.status_code == 400
    assert "readable" in response.get_json()["error"]


def test_match_valid_resume(client, make_pdf):
    response = post_match(client, make_pdf(FRONTEND_RESUME))
    assert response.status_code == 200

    result = response.get_json()["result"]
    assert 0 <= result["match_score"] <= 100
    assert "react" in result["skills"]["matched_skills"]
    assert "profile" in result


def test_relevant_resume_is_more_similar_than_irrelevant(client, make_pdf):
    relevant = post_match(client, make_pdf(FRONTEND_RESUME)).get_json()
    irrelevant = post_match(client, make_pdf(MECHANIC_RESUME)).get_json()

    assert (
        relevant["result"]["raw_similarity"]
        > irrelevant["result"]["raw_similarity"]
    )


def test_rank_orders_candidates_and_reports_failures(client, make_pdf):
    data = {
        "resumes": [
            (io.BytesIO(make_pdf(MECHANIC_RESUME)), "mechanic.pdf"),
            (io.BytesIO(make_pdf(FRONTEND_RESUME)), "frontend.pdf"),
            (io.BytesIO(b"text"), "notes.txt"),
        ],
        "job_description": JOB,
    }
    response = client.post("/api/resumes/rank", data=data, content_type=FORM)
    assert response.status_code == 200

    body = response.get_json()
    names = [c["filename"] for c in body["candidates"]]

    assert names == ["frontend.pdf", "mechanic.pdf"]
    assert body["candidates"][0]["rank"] == 1
    assert body["failed"][0]["filename"] == "notes.txt"


def test_rank_requires_files(client):
    response = client.post(
        "/api/resumes/rank", data={"job_description": JOB}, content_type=FORM
    )
    assert response.status_code == 400


def test_history_and_stats_are_saved_and_cleared(client, make_pdf):
    post_match(client, make_pdf(FRONTEND_RESUME))

    history = client.get("/api/history").get_json()["history"]
    assert len(history) == 1
    assert history[0]["filename"] == "cv.pdf"

    stats = client.get("/api/stats").get_json()
    assert stats["total"] == 1

    client.delete("/api/history")
    assert client.get("/api/stats").get_json()["total"] == 0


def test_recommend_returns_jobs(client, make_pdf):
    data = {"resume": (io.BytesIO(make_pdf(FRONTEND_RESUME)), "cv.pdf")}
    response = client.post(
        "/api/resumes/recommend", data=data, content_type=FORM
    )
    assert response.status_code == 200

    jobs = response.get_json()["recommendations"]
    assert len(jobs) > 0
    assert {"title", "category", "match_score"} <= set(jobs[0])