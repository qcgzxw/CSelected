from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterSeries(BaseModel, db.Model):
    __tablename__ = "router_series"

    brand_id = db.Column(_pk_type, db.ForeignKey("brands.id"), nullable=False)
    slug = db.Column(db.String(160), nullable=False, unique=True)
    name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=True)
    series_type = db.Column(db.String(32), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    routers = db.relationship("RouterModel", backref="series", lazy="dynamic")

    __table_args__ = (
        db.UniqueConstraint("brand_id", "name", name="uq_router_series_brand_id_name"),
    )
