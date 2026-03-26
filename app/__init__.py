from __future__ import annotations

from pathlib import Path

from apiflask import APIFlask

from app.api import brands_bp, cpus_bp, meta_bp, rankings_bp, routers_bp
from app.extensions import db
import app.models  # noqa: F401


def create_app(config_object: str | object | None = None) -> APIFlask:
    app = APIFlask(
        __name__,
        title="Router Database API",
        version="1.0",
        spec_path="/api/openapi.json",
        docs_path="/api/apidocs",
        docs_oauth2_redirect_path=None,
    )

    if config_object is None:
        app.config.from_object("app.config.Config")
    else:
        app.config.from_object(config_object)

    app.config["OPENAPI_VERSION"] = "3.0.3"

    Path(app.config["SQLALCHEMY_DATABASE_URI"].removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    app.register_blueprint(routers_bp)
    app.register_blueprint(brands_bp)
    app.register_blueprint(cpus_bp)
    app.register_blueprint(rankings_bp)
    app.register_blueprint(meta_bp)
    from app.commands.import_catalog import import_catalog_command, import_catalog_dir_command
    from app.commands.seed_demo import seed_demo_command

    app.cli.add_command(import_catalog_command)
    app.cli.add_command(import_catalog_dir_command)
    app.cli.add_command(seed_demo_command)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
