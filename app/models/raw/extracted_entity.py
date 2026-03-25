from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class ExtractedEntity(BaseModel, db.Model):
    __tablename__ = "extracted_entities"

    extraction_run_id = db.Column(_pk_type, db.ForeignKey("extraction_runs.id"), nullable=False)
    entity_type = db.Column(db.String(32), nullable=False)
    entity_key = db.Column(db.String(255), nullable=False)
    data_json = db.Column(db.JSON, nullable=False)
    confidence_score = db.Column(db.Numeric(5, 2), nullable=True)
    needs_review = db.Column(db.Boolean, nullable=False, default=False)
    validation_errors_json = db.Column(db.JSON, nullable=True)

    __table_args__ = (
        db.UniqueConstraint(
            "extraction_run_id",
            "entity_type",
            "entity_key",
            name="uq_extracted_entities_run_type_key",
        ),
    )
