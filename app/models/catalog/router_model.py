from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterModel(BaseModel, db.Model):
    __tablename__ = "router_models"

    brand_id = db.Column(_pk_type, db.ForeignKey("brands.id"), nullable=False)
    series_id = db.Column(_pk_type, db.ForeignKey("router_series.id"), nullable=True)
    cpu_chip_id = db.Column(_pk_type, db.ForeignKey("cpu_chips.id"), nullable=True)
    slug = db.Column(db.String(160), nullable=False, unique=True)
    model_name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=False)
    normalized_model = db.Column(db.String(255), nullable=True)
    product_type = db.Column(db.String(32), nullable=False, default="router")
    device_role = db.Column(db.String(32), nullable=True)
    market_status = db.Column(db.String(32), nullable=True)
    wifi_generation_main = db.Column(db.String(32), nullable=True)
    band_count = db.Column(db.SmallInteger, nullable=True)
    supports_24ghz = db.Column(db.Boolean, nullable=True)
    supports_5ghz = db.Column(db.Boolean, nullable=True)
    supports_6ghz = db.Column(db.Boolean, nullable=True)
    supports_mlo = db.Column(db.Boolean, nullable=True)
    supports_320mhz = db.Column(db.Boolean, nullable=True)
    wifi_total_rating = db.Column(db.Integer, nullable=True)
    price_cny = db.Column(db.Integer, nullable=True)
    price_band = db.Column(db.String(32), nullable=True)
    mesh_support = db.Column(db.Boolean, nullable=True)
    usb_support = db.Column(db.Boolean, nullable=True)
    flashable_status_cached = db.Column(db.String(32), nullable=True)
    cpu_score_cached = db.Column(db.Numeric(8, 2), nullable=True)
    signal_score = db.Column(db.Numeric(8, 2), nullable=True)
    overall_score = db.Column(db.Numeric(8, 2), nullable=True)
    value_score = db.Column(db.Numeric(8, 2), nullable=True)
    release_year = db.Column(db.SmallInteger, nullable=True)
    eol_year = db.Column(db.SmallInteger, nullable=True)
    cover_image_url = db.Column(db.String(1024), nullable=True)
    hero_summary = db.Column(db.String(255), nullable=True)
    is_recommended = db.Column(db.Boolean, nullable=False, default=False)
    is_featured = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    specs = db.relationship("RouterSpec", backref="router_model", uselist=False, cascade="all, delete-orphan")
    scores = db.relationship("RouterScore", backref="router_model", uselist=False, cascade="all, delete-orphan")
    source_links = db.relationship("RouterSourceLink", backref="router_model", lazy="dynamic", cascade="all, delete-orphan")
    editorial = db.relationship("RouterEditorial", backref="router_model", uselist=False, cascade="all, delete-orphan")
    firmware_supports = db.relationship("RouterFirmwareSupport", backref="router_model", lazy="dynamic", cascade="all, delete-orphan")
    commerce_links = db.relationship("RouterCommerceLink", backref="router_model", lazy="dynamic", cascade="all, delete-orphan")
