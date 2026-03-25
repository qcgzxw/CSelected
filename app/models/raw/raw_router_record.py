from __future__ import annotations

from datetime import UTC, datetime

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RawRouterRecord(BaseModel, db.Model):
    __tablename__ = "raw_router_records"

    source_page_id = db.Column(_pk_type, db.ForeignKey("source_pages.id"), nullable=False)
    source_site_id = db.Column(_pk_type, db.ForeignKey("source_sites.id"), nullable=False)
    source_url = db.Column(db.String(1024), nullable=False)
    record_type = db.Column(db.String(32), nullable=False, default="router_model")
    external_record_id = db.Column(db.String(255), nullable=True)
    brand_text = db.Column(db.String(255), nullable=True)
    series_text = db.Column(db.String(255), nullable=True)
    model_text = db.Column(db.String(255), nullable=True)
    title_text = db.Column(db.String(255), nullable=True)
    cpu_text = db.Column(db.String(255), nullable=True)
    price_text = db.Column(db.String(255), nullable=True)
    raw_data_json = db.Column(db.JSON, nullable=True)
    parse_status = db.Column(db.String(32), nullable=False, default="pending")
    needs_review = db.Column(db.Boolean, nullable=False, default=False)
    ingested_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))
