from __future__ import annotations

from app.extensions import db
from app.models.base import BaseModel, _pk_type


class CpuAlias(BaseModel, db.Model):
    __tablename__ = "cpu_aliases"

    cpu_chip_id = db.Column(_pk_type, db.ForeignKey("cpu_chips.id"), nullable=False)
    alias_name = db.Column(db.String(255), nullable=False)
    alias_type = db.Column(db.String(32), nullable=True)
    is_primary = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (
        db.UniqueConstraint("cpu_chip_id", "alias_name", name="uq_cpu_aliases_cpu_chip_id_alias_name"),
    )
