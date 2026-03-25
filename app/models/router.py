from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class Router(BaseModel, db.Model):
    __tablename__ = "routers"

    brand_id = db.Column(db.BigInteger, db.ForeignKey("brands.id"), nullable=False)
    cpu_id = db.Column(db.BigInteger, db.ForeignKey("cpus.id"), nullable=True)
    slug = db.Column(db.String(160), nullable=False, unique=True)
    model_name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=False)
    normalized_model = db.Column(db.String(255), nullable=True)
    series_name = db.Column(db.String(255), nullable=True)
    product_type = db.Column(db.String(32), nullable=False, default="router")
    positioning = db.Column(db.String(64), nullable=True)
    market_status = db.Column(db.String(32), nullable=True)
    release_date = db.Column(db.Date, nullable=True)
    eol_date = db.Column(db.Date, nullable=True)
    cover_image_url = db.Column(db.String(1024), nullable=True)
    gallery_json = db.Column(db.JSON, nullable=True)
    hero_summary = db.Column(db.String(255), nullable=True)
    is_recommended = db.Column(db.Boolean, nullable=False, default=False)
    is_featured = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    brand = db.relationship("Brand", back_populates="routers")
    cpu = db.relationship("Cpu", back_populates="routers")
    specs = db.relationship("RouterSpec", back_populates="router", uselist=False, cascade="all, delete-orphan")
    prices = db.relationship("RouterPrice", back_populates="router", lazy="dynamic", cascade="all, delete-orphan")
    highlights = db.relationship("RouterHighlight", back_populates="router", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (db.UniqueConstraint("brand_id", "normalized_model", name="uq_routers_brand_id_normalized_model"),)

