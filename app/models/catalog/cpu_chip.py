from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class CpuChip(BaseModel, db.Model):
    __tablename__ = "cpu_chips"

    slug = db.Column(db.String(160), nullable=False, unique=True)
    vendor = db.Column(db.String(255), nullable=False)
    model_name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=True)
    architecture = db.Column(db.String(64), nullable=True)
    core_count = db.Column(db.SmallInteger, nullable=True)
    thread_count = db.Column(db.SmallInteger, nullable=True)
    base_freq_ghz = db.Column(db.Numeric(6, 2), nullable=True)
    max_freq_ghz = db.Column(db.Numeric(6, 2), nullable=True)
    process_nm = db.Column(db.SmallInteger, nullable=True)
    switch_chip = db.Column(db.String(255), nullable=True)
    wifi_soc_integrated = db.Column(db.Boolean, nullable=True)
    cpu_score = db.Column(db.Numeric(8, 2), nullable=True)
    score_source = db.Column(db.String(255), nullable=True)
    tier_rank = db.Column(db.Integer, nullable=True)
    launch_year = db.Column(db.SmallInteger, nullable=True)
    status = db.Column(db.String(32), nullable=True)
    raw_spec_json = db.Column(db.JSON, nullable=True)

    aliases = db.relationship("CpuAlias", backref="cpu_chip", lazy="dynamic")
    routers = db.relationship("RouterModel", backref="cpu_chip", lazy="dynamic")

    __table_args__ = (
        db.UniqueConstraint("vendor", "model_name", name="uq_cpu_chips_vendor_model_name"),
    )
