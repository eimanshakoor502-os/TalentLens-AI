import json
import os
import sqlite3
from collections import Counter
from datetime import datetime, timezone

DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "talentlens.db"
)

BUCKETS = [(0, 20), (20, 40), (40, 60), (60, 80), (80, 101)]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                filename TEXT NOT NULL,
                job_summary TEXT,
                match_score REAL NOT NULL,
                skill_match_percent REAL,
                matched_skills TEXT NOT NULL,
                missing_skills TEXT NOT NULL,
                mode TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_analysis(filename, job_description, match_score,
                  skill_match_percent, matched, missing, mode):
    # Public demo: set STORE_HISTORY=false so visitors' data is never saved
    if os.environ.get("STORE_HISTORY", "true").lower() != "true":
        return

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO analyses
            (created_at, filename, job_summary, match_score,
             skill_match_percent, matched_skills, missing_skills, mode)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                filename,
                " ".join(job_description.split())[:80],
                match_score,
                skill_match_percent,
                json.dumps(matched),
                json.dumps(missing),
                mode,
            ),
        )
        conn.commit()
    except Exception as error:
        print("Could not save analysis:", error)
    finally:
        conn.close()


def get_history(limit=200):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM analyses ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    finally:
        conn.close()

    history = []
    for row in rows:
        item = dict(row)
        item["matched_skills"] = json.loads(item["matched_skills"])
        item["missing_skills"] = json.loads(item["missing_skills"])
        history.append(item)
    return history


def clear_history():
    conn = get_connection()
    try:
        conn.execute("DELETE FROM analyses")
        conn.commit()
    finally:
        conn.close()


def get_stats():
    history = get_history(limit=10000)
    scores = [item["match_score"] for item in history]

    distribution = []
    for low, high in BUCKETS:
        label = f"{low}-{min(high, 100)}"
        count = sum(1 for s in scores if low <= s < high)
        distribution.append({"range": label, "count": count})

    missing_counter = Counter()
    for item in history:
        missing_counter.update(item["missing_skills"])

    top_missing = [
        {"skill": skill, "count": count}
        for skill, count in missing_counter.most_common(6)
    ]

    return {
        "total": len(history),
        "average_match": round(sum(scores) / len(scores), 1) if scores else None,
        "best_match": round(max(scores), 1) if scores else None,
        "distribution": distribution,
        "top_missing": top_missing,
    }