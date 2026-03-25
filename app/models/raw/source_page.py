from __future__ import annotations

from datetime import UTC, datetime

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class SourcePage(BaseModel, db.Model):
    __tablename__ = "source_pages"

    source_site_id = db.Column(_pk_type, db.ForeignKey("source_sites.id"), nullable=False)
    page_url = db.Column(db.String(1024), nullable=False)
    page_type = db.Column(db.String(32), nullable=False)
    external_id = db.Column(db.String(255), nullable=True)
    title = db.Column(db.String(255), nullable=True)
    lang_code = db.Column(db.String(16), nullable=True)
    http_status = db.Column(db.Integer, nullable=True)
    content_hash = db.Column(db.String(128), nullable=True)
    html_snapshot = db.Column(db.Text, nullable=True)
    text_snapshot = db.Column(db.Text, nullable=True)
    payload_json = db.Column(db.JSON, nullable=True)
    fetched_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))
    crawl_status = db.Column(db.String(32), nullable=False, default="success")

    raw_router_records = db.relationship("RawRouterRecord", backref="source_page", lazy="dynamic")
