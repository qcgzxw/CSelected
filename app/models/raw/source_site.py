from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class SourceSite(BaseModel, db.Model):
    __tablename__ = "source_sites"

    site_key = db.Column(db.String(64), nullable=False, unique=True)
    site_name = db.Column(db.String(255), nullable=False)
    site_type = db.Column(db.String(32), nullable=False)
    base_url = db.Column(db.String(1024), nullable=True)
    default_trust_score = db.Column(db.Numeric(5, 2), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    pages = db.relationship("SourcePage", backref="source_site", lazy="dynamic")
    raw_router_records = db.relationship("RawRouterRecord", backref="source_site", lazy="dynamic")
