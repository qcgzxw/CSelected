from __future__ import annotations

from flask import Blueprint
from sqlalchemy import func

from app.api.responses import ok_item
from app.extensions import db
from app.models import Brand, RouterModel


meta_bp = Blueprint("meta_v2", __name__)


@meta_bp.get("/api/meta/filters")
def get_filters():
    brands = (
        db.session.query(
            Brand.slug,
            Brand.name_cn,
            func.count(RouterModel.id).label("count"),
        )
        .outerjoin(RouterModel, RouterModel.brand_id == Brand.id)
        .group_by(Brand.id)
        .order_by(Brand.sort_order.asc(), Brand.id.asc())
        .all()
    )
    wifi_generations = (
        db.session.query(
            RouterModel.wifi_generation_main,
            func.count(RouterModel.id).label("count"),
        )
        .filter(RouterModel.wifi_generation_main.isnot(None))
        .group_by(RouterModel.wifi_generation_main)
        .order_by(RouterModel.wifi_generation_main.asc())
        .all()
    )
    return ok_item(
        {
            "brands": [
                {"slug": row.slug, "name_cn": row.name_cn, "count": row.count}
                for row in brands
            ],
            "wifi_generations": [
                {"value": row.wifi_generation_main, "count": row.count}
                for row in wifi_generations
            ],
        }
    )
