import contextlib
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from web_app.app import create_app  # noqa: E402
from web_app.extensions import db  # noqa: E402


def before_scenario(context, scenario):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    context.db_path = path
    context.app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "behave-secret",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{Path(path).as_posix()}",
        }
    )
    context.client = context.app.test_client()
    context.session_id = None
    context.response = None
    context.entries = {}
    context.last_name = None

    with context.app.app_context():
        db.drop_all()
        db.create_all()


def after_scenario(context, scenario):
    with context.app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()

    with contextlib.suppress(OSError):
        os.unlink(context.db_path)
