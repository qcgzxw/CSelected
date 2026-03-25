from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel


class Cpu(BaseModel, db.Model):
    __tablename__ = "cpus"

    slug = db.Column(db.String(160), nullable=False, unique=True)
    vendor = db.Column(db.String(255), nullable=False)
    model_name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255), nullable=True)
    architecture = db.Column(db.String(64), nullable=True)
    core_count = db.Column(db.SmallInteger, nullable=True)
    thread_count = db.Column(db.SmallInteger, nullable=True)
    base_freq_ghz = db.Column(db.Numeric(6, 2), nullable=True)
    boost_freq_ghz = db.Column(db.Numeric(6, 2), nullable=True)
    process_nm = db.Column(db.SmallInteger, nullable=True)
    launch_date = db.Column(db.Date, nullable=True)
    single_core_score = db.Column(db.Numeric(8, 2), nullable=True)
    multi_core_score = db.Column(db.Numeric(8, 2), nullable=True)
    score_source = db.Column(db.String(255), nullable=True)
    score_date = db.Column(db.Date, nullable=True)
    intro_short = db.Column(db.String(255), nullable=True)
    intro_full = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    routers = db.relationship("Router", back_populates="cpu", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (db.UniqueConstraint("vendor", "model_name", name="uq_cpus_vendor_model_name"),)

