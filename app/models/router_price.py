from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class RouterPrice(BaseModel, db.Model):
    __tablename__ = "router_prices"

    router_id = db.Column(db.BigInteger, db.ForeignKey("routers.id"), nullable=False)
    price_type = db.Column(db.String(16), nullable=False)
    merchant = db.Column(db.String(64), nullable=False)
    channel = db.Column(db.String(32), nullable=True)
    product_url = db.Column(db.String(1024), nullable=True)
    affiliate_url = db.Column(db.String(1024), nullable=True)
    price_cny = db.Column(db.Integer, nullable=True)
    captured_at = db.Column(db.DateTime, nullable=True)
    is_current = db.Column(db.Boolean, nullable=False, default=False)

    router = db.relationship("Router", back_populates="prices")

