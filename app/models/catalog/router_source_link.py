from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterSourceLink(BaseModel, db.Model):
    __tablename__ = "router_source_links"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False)
    source_page_id = db.Column(_pk_type, db.ForeignKey("source_pages.id"), nullable=False)
    link_role = db.Column(db.String(32), nullable=False)
    is_primary = db.Column(db.Boolean, nullable=False, default=False)
    trust_score = db.Column(db.Numeric(5, 2), nullable=True)

    source_page = db.relationship("SourcePage")

    __table_args__ = (
        db.UniqueConstraint(
            "router_model_id",
            "source_page_id",
            "link_role",
            name="uq_router_source_links_router_model_id_source_page_id_link_role",
        ),
    )
