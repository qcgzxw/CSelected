from __future__ import annotations

from flask import Blueprint
from sqlalchemy import func

from app.api.responses import error_response, ok_item, ok_items
from app.extensions import db
from app.models import Brand, RouterModel


brands_bp = Blueprint("brands_v2", __name__)


@brands_bp.get("/api/brands")
def get_brands():
    rows = (
        db.session.query(
            Brand,
            func.count(RouterModel.id).label("router_count"),
        )
        .outerjoin(RouterModel, RouterModel.brand_id == Brand.id)
        .group_by(Brand.id)
        .order_by(Brand.sort_order.asc(), Brand.id.asc())
        .all()
    )
    items = [
        {
            "slug": brand.slug,
            "name_cn": brand.name_cn,
            "name_en": brand.name_en,
            "display_name": brand.display_name,
            "official_site": brand.official_site,
            "logo_url": brand.logo_url,
            "country_code": brand.country_code,
            "brand_tier": brand.brand_tier,
            "router_count": router_count,
            "series_count": brand.series.count(),
        }
        for brand, router_count in rows
    ]
    return ok_items(items, {"total": len(items)})


@brands_bp.get("/api/brands/<slug>")
def get_brand_detail(slug: str):
    row = (
        db.session.query(
            Brand,
            func.count(RouterModel.id).label("router_count"),
        )
        .outerjoin(RouterModel, RouterModel.brand_id == Brand.id)
        .filter(Brand.slug == slug)
        .group_by(Brand.id)
        .first()
    )
    if row is None:
        return error_response("NOT_FOUND", "brand not found", 404)
    brand, router_count = row
    return ok_item(
        {
            "slug": brand.slug,
            "name_cn": brand.name_cn,
            "name_en": brand.name_en,
            "display_name": brand.display_name,
            "official_site": brand.official_site,
            "logo_url": brand.logo_url,
            "country_code": brand.country_code,
            "brand_tier": brand.brand_tier,
            "router_count": router_count,
            "series_count": brand.series.count(),
        }
    )
