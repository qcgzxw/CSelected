from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class ExtractionRun(BaseModel, db.Model):
    __tablename__ = "extraction_runs"

    source_page_id = db.Column(_pk_type, db.ForeignKey("source_pages.id"), nullable=False)
    extractor_type = db.Column(db.String(32), nullable=False)
    extractor_version = db.Column(db.String(64), nullable=False)
    model_name = db.Column(db.String(128), nullable=True)
    prompt_version = db.Column(db.String(128), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="pending")

    source_page = db.relationship("SourcePage")
    extracted_entities = db.relationship("ExtractedEntity", backref="extraction_run", lazy="dynamic")
