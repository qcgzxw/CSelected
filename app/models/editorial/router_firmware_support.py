from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterFirmwareSupport(BaseModel, db.Model):
    __tablename__ = "router_firmware_supports"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False)
    firmware_type = db.Column(db.String(32), nullable=False)
    support_status = db.Column(db.String(32), nullable=False)
    support_url = db.Column(db.String(1024), nullable=True)
    guide_url = db.Column(db.String(1024), nullable=True)
    download_url = db.Column(db.String(1024), nullable=True)
    min_hw_revision = db.Column(db.String(64), nullable=True)
    min_fw_version = db.Column(db.String(64), nullable=True)
    last_verified_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    is_featured = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (
        db.UniqueConstraint("router_model_id", "firmware_type", name="uq_router_firmware_supports_router_model_id_firmware_type"),
    )
