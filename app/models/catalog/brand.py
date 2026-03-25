from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class Brand(BaseModel, db.Model):
    __tablename__ = "brands"

    slug = db.Column(db.String(160), nullable=False, unique=True)
    name_cn = db.Column(db.String(255), nullable=False)
    name_en = db.Column(db.String(255), nullable=True)
    display_name = db.Column(db.String(255), nullable=False)
    parent_brand_id = db.Column(_pk_type, db.ForeignKey("brands.id"), nullable=True)
    official_site = db.Column(db.String(1024), nullable=True)
    logo_url = db.Column(db.String(1024), nullable=True)
    country_code = db.Column(db.String(16), nullable=True)
    brand_tier = db.Column(db.String(32), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    parent_brand = db.relationship("Brand", remote_side="Brand.id", backref="child_brands")
    routers = db.relationship("RouterModel", backref="brand", lazy="dynamic")
    series = db.relationship("RouterSeries", backref="brand", lazy="dynamic")
