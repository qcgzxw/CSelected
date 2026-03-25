from __future__ import annotations

from datetime import UTC, datetime

from app.extensions import db


_pk_type = db.BigInteger().with_variant(db.Integer(), "sqlite")


class TimestampMixin:
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )


class BaseModel(TimestampMixin):
    __abstract__ = True

    id = db.Column(_pk_type, primary_key=True, autoincrement=True)
