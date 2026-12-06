import os
import tempfile
from pathlib import Path

from flask import Flask, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix

from .extensions import db
from .models import OfficeHoursSession
from .routes import bp
from .seed_data import seed_demo_data
from .vercel_demo_sync import restore_missing_sessions


def create_app(test_config=None):
    """Build and configure the Office Hours Queue Flask application."""
    is_vercel = bool(os.environ.get("VERCEL"))
    tmp_dir = Path(tempfile.gettempdir())
    instance_path = str(tmp_dir / "instance") if is_vercel else None

    app = Flask(
        __name__,
        instance_relative_config=True,
        instance_path=instance_path,
    )
    default_db = (
        f"sqlite:///{(tmp_dir / 'office_hours.db').as_posix()}"
        if is_vercel
        else "sqlite:///office_hours.db"
    )

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-secret"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", default_db),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        INSTRUCTOR_PASSWORD=os.environ.get("INSTRUCTOR_PASSWORD", "INST2026"),
        TA_PASSWORD=os.environ.get("TA_PASSWORD", "TA2026"),
        INSTRUCTOR_AUTH_ENABLED=True,
        VERCEL_EPHEMERAL=is_vercel,
    )

    if test_config:
        app.config.update(test_config)

    if app.config.get("TESTING"):
        app.config["VERCEL_EPHEMERAL"] = False
        if not test_config or "INSTRUCTOR_AUTH_ENABLED" not in test_config:
            app.config["INSTRUCTOR_AUTH_ENABLED"] = False

    # Convert postgres:// or postgresql:// to SQLAlchemy's psycopg3 driver URL.
    uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if uri.startswith("postgres://"):
        uri = uri.replace("postgres://", "postgresql+psycopg://", 1)
    elif uri.startswith("postgresql://"):
        uri = uri.replace("postgresql://", "postgresql+psycopg://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = uri

    # Keep pooled cloud Postgres connections healthy after serverless sleep.
    if uri.startswith("postgresql"):
        app.config.setdefault("SQLALCHEMY_ENGINE_OPTIONS", {"pool_pre_ping": True})

    # Respect HTTPS headers when running behind Vercel or Render proxies.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

    db.init_app(app)
    if uri.startswith("sqlite") and ":memory:" not in uri:
        os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()
        if is_vercel and not app.config.get("TESTING") and OfficeHoursSession.query.count() == 0:
            seed_demo_data()

    @app.before_request
    def _sync_vercel_demo_state():
        if request.path.startswith("/static/") or request.path == "/healthz":
            return
        restore_missing_sessions()

    app.register_blueprint(bp)

    @app.errorhandler(403)
    def forbidden(_error):
        return (
            render_template("error.html", code=403, message="You are not allowed to do that."),
            403,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="We could not find that page."), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
