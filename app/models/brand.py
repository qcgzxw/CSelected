from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class Brand(BaseModel, db.Model):
    __tablename__ = "brands"

    slug = db.Column(db.String(160), nullable=False, unique=True)
    name_cn = db.Column(db.String(255), nullable=False)
    name_en = db.Column(db.String(255), nullable=True)
    display_name = db.Column(db.String(255), nullable=False)
    logo_url = db.Column(db.String(1024), nullable=True)
    official_site = db.Column(db.String(1024), nullable=True)
    country_code = db.Column(db.String(16), nullable=True)
    founded_year = db.Column(db.SmallInteger, nullable=True)
    brand_tier = db.Column(db.String(32), nullable=True)
    intro_short = db.Column(db.String(255), nullable=True)
    intro_full = db.Column(db.Text, nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    routers = db.relationship("Router", back_populates="brand", lazy="dynamic", cascade="all, delete-orphan")

