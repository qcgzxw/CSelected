from __future__ import annotations

from apiflask import APIBlueprint, abort

from app.api.schemas import RouterCompareQuery, RouterCompareResponse, RouterDetailResponse, RouterListQuery, RouterListResponse
from app.services.query.router_query_service import (
    get_router_by_slug,
    get_routers_by_slugs,
    list_routers,
    load_router_context,
    serialize_router_compare_row,
    serialize_router_detail,
    serialize_router_list_item,
)


routers_bp = APIBlueprint("routers_v2", __name__, tag="Routers")


def _pagination_meta(pagination, page_size: int) -> dict:
    return {
        "page": pagination.page,
        "page_size": page_size,
        "pages": pagination.pages,
        "total": pagination.total,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev,
    }


@routers_bp.get("/api/routers")
@routers_bp.input(RouterListQuery, location="query")
@routers_bp.output(RouterListResponse)
def get_routers(query_data):
    pagination = list_routers(
        page=query_data["page"],
        per_page=query_data["page_size"],
        brand_slug=query_data.get("brand"),
        cpu_slug=query_data.get("cpu_slug"),
        wifi_generation=query_data.get("wifi_gen"),
        price_min=query_data.get("price_min"),
        price_max=query_data.get("price_max"),
        has_2_5g=query_data.get("has_2_5g"),
        has_10g=query_data.get("has_10g"),
        mesh=query_data.get("mesh"),
        usb=query_data.get("usb"),
        flashable=query_data.get("flashable"),
        highlights=query_data.get("highlights"),
    )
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


@routers_bp.get("/api/routers/<string:slug>")
@routers_bp.output(RouterDetailResponse)
def get_router_detail(slug: str):
    router = get_router_by_slug(slug)
    if router is None:
        abort(404, message="router not found")

    price_map, highlight_map = load_router_context([router])
    return serialize_router_detail(
        router,
        price_map=price_map.get(router.id),
        highlights=highlight_map.get(router.id),
    )


@routers_bp.get("/api/routers/compare")
@routers_bp.input(RouterCompareQuery, location="query")
@routers_bp.output(RouterCompareResponse)
def compare_routers(query_data):
    slugs = [slug.strip() for slug in query_data["slugs"].split(",") if slug.strip()]
    if len(set(slugs)) != len(slugs):
        abort(400, message="duplicate slugs are not allowed")

    routers = get_routers_by_slugs(slugs)
    if len(routers) != len(slugs):
        found_slugs = {router.slug for router in routers}
        missing_slugs = [slug for slug in slugs if slug not in found_slugs]
        abort(404, message=f"router not found: {', '.join(missing_slugs)}")

    return serialize_router_compare_row(routers)
