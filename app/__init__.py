from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify

from app.extensions import db
import app.models  # noqa: F401
from app.api import meta_bp, routers_bp


def create_app(config_object: str | object | None = None) -> Flask:
    app = Flask(__name__)

    if config_object is None:
        app.config.from_object("app.config.Config")
    else:
        app.config.from_object(config_object)

    Path(app.config["SQLALCHEMY_DATABASE_URI"].removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    app.register_blueprint(routers_bp)
    app.register_blueprint(meta_bp)
    from app.commands.import_catalog import import_catalog_command

    app.cli.add_command(import_catalog_command)

    @app.get("/api/health")
    def health():
        return jsonify({"item": {"status": "ok"}})

    return app
