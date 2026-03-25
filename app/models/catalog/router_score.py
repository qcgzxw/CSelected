from __future__ import annotations

from datetime import UTC, datetime

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterScore(BaseModel, db.Model):
    __tablename__ = "router_scores"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False, unique=True)
    cpu_score = db.Column(db.Numeric(8, 2), nullable=True)
    signal_score = db.Column(db.Numeric(8, 2), nullable=True)
    stability_score = db.Column(db.Numeric(8, 2), nullable=True)
    firmware_score = db.Column(db.Numeric(8, 2), nullable=True)
    value_score = db.Column(db.Numeric(8, 2), nullable=True)
    heat_score = db.Column(db.Numeric(8, 2), nullable=True)
    expandability_score = db.Column(db.Numeric(8, 2), nullable=True)
    overall_score = db.Column(db.Numeric(8, 2), nullable=True)
    cpu_rank = db.Column(db.Integer, nullable=True)
    signal_rank = db.Column(db.Integer, nullable=True)
    overall_rank = db.Column(db.Integer, nullable=True)
    score_version = db.Column(db.String(64), nullable=True)
    score_note = db.Column(db.String(255), nullable=True)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
