from __future__ import annotations

from apiflask import APIBlueprint, abort
from sqlalchemy import func

from app.api.schemas import BrandDetailResponse, BrandListResponse, BrandRoutersQuery, RouterListResponse
from app.extensions import db
from app.models import Brand, Router
from app.services.query.router_query_service import list_routers, load_router_context, serialize_router_list_item


brands_bp = APIBlueprint("brands_v2", __name__, tag="Brands")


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


def _pagination_meta(pagination, page_size: int) -> dict:
    return {
        "page": pagination.page,
        "page_size": page_size,
        "pages": pagination.pages,
        "total": pagination.total,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev,
    }


def _get_brand_or_404(slug: str) -> Brand:
    brand = Brand.query.filter_by(slug=slug).first()
    if brand is None:
        abort(404, message="brand not found")
    return brand


@brands_bp.get("/api/brands")
@brands_bp.output(BrandListResponse)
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
    return {"items": items, "meta": {"total": len(items)}}


@brands_bp.get("/api/brands/<string:slug>")
@brands_bp.output(BrandDetailResponse)
def get_brand_detail(slug: str):
    brand = _get_brand_or_404(slug)
    return _serialize_brand_item(brand, brand.routers.count())


@brands_bp.get("/api/brands/<string:slug>/routers")
@brands_bp.input(BrandRoutersQuery, location="query")
@brands_bp.output(RouterListResponse)
def get_brand_routers(query_data, slug: str):
    brand = _get_brand_or_404(slug)
    pagination = list_routers(page=query_data["page"], per_page=query_data["page_size"], brand_slug=brand.slug)
    price_map, highlight_map = load_router_context(list(pagination.items))
    return {
        "items": [
            serialize_router_list_item(
                router,
                price_map=price_map.get(router.id),
                highlights=highlight_map.get(router.id),
            )
            for router in pagination.items
        ],
        "meta": _pagination_meta(pagination, query_data["page_size"]),
    }
