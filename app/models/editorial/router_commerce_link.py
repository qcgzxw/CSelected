from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterCommerceLink(BaseModel, db.Model):
    __tablename__ = "router_commerce_links"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False)
    merchant = db.Column(db.String(64), nullable=False)
    link_type = db.Column(db.String(32), nullable=False)
    url = db.Column(db.String(1024), nullable=True)
    affiliate_url = db.Column(db.String(1024), nullable=True)
    availability_status = db.Column(db.String(32), nullable=True)
    last_seen_price_cny = db.Column(db.Integer, nullable=True)
    price_updated_at = db.Column(db.DateTime, nullable=True)

    __table_args__ = (
        db.UniqueConstraint(
            "router_model_id",
            "merchant",
            "link_type",
            name="uq_router_commerce_links_router_model_id_merchant_link_type",
        ),
    )
