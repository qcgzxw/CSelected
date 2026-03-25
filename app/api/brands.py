from __future__ import annotations

from flask import Blueprint, request
from sqlalchemy import func

from app.api.responses import error_response, ok_item, ok_items
from app.extensions import db
from app.models import Brand, Router
from app.services.query.router_query_service import list_routers, load_router_context, serialize_router_list_item


brands_bp = Blueprint("brands_v2", __name__)


def _serialize_brand_item(brand: Brand, router_count: int) -> dict:
    return {
        "slug": brand.slug,
        "name_cn": brand.name_cn,
        "name_en": brand.name_en,
        "display_name": brand.display_name,
        "official_site": brand.official_site,
        "logo_url": brand.logo_url,
        "country_code": brand.country_code,
        "brand_tier": brand.brand_tier,
        "intro_short": brand.intro_short,
        "intro_full": brand.intro_full,
        "router_count": router_count,
    }


def _get_brand_or_404(slug: str) -> Brand | None:
    return Brand.query.filter_by(slug=slug).first()


@brands_bp.get("/api/brands")
def get_brands():
    rows = (
        db.session.query(
            Brand,
            func.count(Router.id).label("router_count"),
        )
        .outerjoin(Router, Router.brand_id == Brand.id)
        .group_by(Brand.id)
        .order_by(Brand.sort_order.asc(), Brand.id.asc())
        .all()
    )
    items = [_serialize_brand_item(brand, router_count) for brand, router_count in rows]
    return ok_items(items, {"total": len(items)})


@brands_bp.get("/api/brands/<slug>")
def get_brand_detail(slug: str):
    brand = _get_brand_or_404(slug)
    if brand is None:
        return error_response("NOT_FOUND", "brand not found", 404)

    return ok_item(_serialize_brand_item(brand, brand.routers.count()))


@brands_bp.get("/api/brands/<slug>/routers")
def get_brand_routers(slug: str):
    brand = _get_brand_or_404(slug)
    if brand is None:
        return error_response("NOT_FOUND", "brand not found", 404)

    page = request.args.get("page", 1, type=int)
    page_size = request.args.get("page_size", type=int)
    if page_size is None:
        page_size = request.args.get("per_page", 20, type=int)
    page_size = min(page_size, 100)

    pagination = list_routers(page=page, per_page=page_size, brand_slug=brand.slug)
    price_map, highlight_map = load_router_context(list(pagination.items))
    return ok_items(
        [
            serialize_router_list_item(
                router,
                price_map=price_map.get(router.id),
                highlights=highlight_map.get(router.id),
            )
            for router in pagination.items
        ],
        {
            "total": pagination.total,
            "page": page,
            "per_page": page_size,
            "pages": pagination.pages,
        },
    )
