from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class RouterSpec(BaseModel, db.Model):
    __tablename__ = "router_specs"

    router_model_id = db.Column(_pk_type, db.ForeignKey("router_models.id"), nullable=False, unique=True)
    cpu_model_text = db.Column(db.String(255), nullable=True)
    cpu_cores = db.Column(db.SmallInteger, nullable=True)
    cpu_threads = db.Column(db.SmallInteger, nullable=True)
    cpu_freq_ghz = db.Column(db.Numeric(6, 2), nullable=True)
    ram_mb = db.Column(db.Integer, nullable=True)
    flash_mb = db.Column(db.Integer, nullable=True)
    storage_mb = db.Column(db.Integer, nullable=True)
    antenna_count = db.Column(db.SmallInteger, nullable=True)
    antenna_type = db.Column(db.String(32), nullable=True)
    rate_24_mbps = db.Column(db.Integer, nullable=True)
    rate_5_mbps = db.Column(db.Integer, nullable=True)
    rate_6_mbps = db.Column(db.Integer, nullable=True)
    wan_ports = db.Column(db.SmallInteger, nullable=True)
    lan_ports = db.Column(db.SmallInteger, nullable=True)
    wan_lan_combo_ports = db.Column(db.SmallInteger, nullable=True)
    port_1g_count = db.Column(db.SmallInteger, nullable=True)
    port_2_5g_count = db.Column(db.SmallInteger, nullable=True)
    port_5g_count = db.Column(db.SmallInteger, nullable=True)
    port_10g_count = db.Column(db.SmallInteger, nullable=True)
    usb_ports = db.Column(db.SmallInteger, nullable=True)
    usb_2_count = db.Column(db.SmallInteger, nullable=True)
    usb_3_count = db.Column(db.SmallInteger, nullable=True)
    max_theoretical_devices = db.Column(db.Integer, nullable=True)
    recommended_area_m2_min = db.Column(db.Integer, nullable=True)
    recommended_area_m2_max = db.Column(db.Integer, nullable=True)
    power_input = db.Column(db.String(64), nullable=True)
    raw_spec_json = db.Column(db.JSON, nullable=True)
