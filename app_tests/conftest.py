import os
import tempfile
from pathlib import Path

import pytest

from web_app.app import create_app
from web_app.extensions import db
from web_app.models import OfficeHoursSession


@pytest.fixture
def app():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{Path(path).as_posix()}",
        }
    )

    with app.app_context():
        db.drop_all()
        db.create_all()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()

    os.unlink(path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def make_session(app):
    def _make(course="SET 312", instructor="Course Instructor", avg_minutes=8, is_open=True):
        with app.app_context():
            office_session = OfficeHoursSession(
                course=course,
                instructor=instructor,
                avg_minutes=avg_minutes,
                is_open=is_open,
            )
            db.session.add(office_session)
            db.session.commit()
            return office_session.id

    return _make


@pytest.fixture
def join(client):
    def _join(session_id, name="Student A", topic="Lab 4 timing", student_id=None, **extra):
        resolved_id = (
            f"ID-{''.join(name.split()).lower()}" if student_id is None else student_id
        )
        data = {"student_id": resolved_id, "name": name, "topic": topic}
        data.update(extra)
        return client.post(
            f"/session/{session_id}/join",
            data=data,
            follow_redirects=True,
        )

    return _join
