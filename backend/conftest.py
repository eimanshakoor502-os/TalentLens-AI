import fitz
import pytest

import database.db as db
from app import app as flask_app


@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    """Every test uses its own empty database, never the real one."""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    return flask_app.test_client()


@pytest.fixture
def make_pdf():
    """Create a small PDF in memory from plain text."""

    def _make(text):
        document = fitz.open()
        page = document.new_page()
        if text:
            page.insert_textbox(fitz.Rect(50, 50, 550, 800), text, fontsize=10)
        data = document.tobytes()
        document.close()
        return data

    return _make