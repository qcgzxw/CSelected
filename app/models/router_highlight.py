from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class RouterHighlight(BaseModel, db.Model):
    __tablename__ = "router_highlights"

    router_id = db.Column(db.BigInteger, db.ForeignKey("routers.id"), nullable=False)
    key = db.Column(db.String(64), nullable=False)
    label = db.Column(db.String(255), nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    router = db.relationship("Router", back_populates="highlights")

    __table_args__ = (db.UniqueConstraint("router_id", "key", name="uq_router_highlights_router_id_key"),)

