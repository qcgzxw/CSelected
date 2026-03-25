from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterEditorial(BaseModel, db.Model):
    __tablename__ = "router_editorials"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False, unique=True)
    short_recommendation = db.Column(db.String(255), nullable=True)
    recommendation_text = db.Column(db.Text, nullable=True)
    pros_json = db.Column(db.JSON, nullable=True)
    cons_json = db.Column(db.JSON, nullable=True)
    fit_for_json = db.Column(db.JSON, nullable=True)
    not_fit_for_json = db.Column(db.JSON, nullable=True)
    risk_notes_json = db.Column(db.JSON, nullable=True)
    editor_note = db.Column(db.Text, nullable=True)
    content_status = db.Column(db.String(32), nullable=False, default="draft")
    last_reviewed_at = db.Column(db.DateTime, nullable=True)
