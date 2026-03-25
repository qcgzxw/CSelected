from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class FieldEvidence(BaseModel, db.Model):
    __tablename__ = "field_evidence"

    entity_type = db.Column(db.String(32), nullable=False)
    entity_id = db.Column(_pk_type, nullable=False)
    field_name = db.Column(db.String(64), nullable=False)
    source_page_id = db.Column(_pk_type, db.ForeignKey("source_pages.id"), nullable=False)
    extraction_run_id = db.Column(_pk_type, db.ForeignKey("extraction_runs.id"), nullable=True)
    raw_value = db.Column(db.Text, nullable=True)
    normalized_value = db.Column(db.Text, nullable=True)
    confidence_score = db.Column(db.Numeric(5, 2), nullable=True)
    is_selected = db.Column(db.Boolean, nullable=False, default=False)
    evidence_note = db.Column(db.Text, nullable=True)

    source_page = db.relationship("SourcePage")
    extraction_run = db.relationship("ExtractionRun")
