from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import error_response, ok_item, ok_items
from app.services.query.router_query_service import (
    get_router_by_slug,
    get_routers_by_slugs,
    list_routers,
    load_router_context,
    serialize_router_detail,
    serialize_router_list_item,
    serialize_router_compare_row,
)


routers_bp = Blueprint("routers_v2", __name__)


@routers_bp.get("/api/routers")
def get_routers():
    page = request.args.get("page", 1, type=int)
    page_size = request.args.get("page_size", type=int)
    if page_size is None:
        page_size = request.args.get("per_page", 20, type=int)
    page_size = min(page_size, 100)

    pagination = list_routers(
        page=page,
        per_page=page_size,
        brand_slug=request.args.get("brand"),
        cpu_slug=request.args.get("cpu_slug"),
        wifi_generation=request.args.get("wifi_gen"),
        price_min=request.args.get("price_min", type=int),
        price_max=request.args.get("price_max", type=int),
        has_2_5g=request.args.get("has_2_5g"),
        has_10g=request.args.get("has_10g"),
        mesh=request.args.get("mesh"),
        usb=request.args.get("usb"),
        flashable=request.args.get("flashable"),
        highlights=request.args.get("highlights"),
    )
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


@routers_bp.get("/api/routers/<slug>")
def get_router_detail(slug: str):
    router = get_router_by_slug(slug)
    if router is None:
        return error_response("NOT_FOUND", "router not found", 404)

    price_map, highlight_map = load_router_context([router])
    return ok_item(
        serialize_router_detail(
            router,
            price_map=price_map.get(router.id),
            highlights=highlight_map.get(router.id),
        )
    )


@routers_bp.get("/api/routers/compare")
def compare_routers():
    slugs = [slug.strip() for slug in request.args.get("slugs", "").split(",") if slug.strip()]
    if not slugs:
        return error_response("BAD_REQUEST", "slugs are required", 400)
    if len(set(slugs)) != len(slugs):
        return error_response("BAD_REQUEST", "duplicate slugs are not allowed", 400)

    routers = get_routers_by_slugs(slugs)
    if len(routers) != len(slugs):
        found_slugs = {router.slug for router in routers}
        missing_slugs = [slug for slug in slugs if slug not in found_slugs]
        return error_response("NOT_FOUND", f"router not found: {', '.join(missing_slugs)}", 404)
    if not routers:
        return ok_items([], {"total": 0})

    return ok_items([serialize_router_compare_row(routers)], {"total": 1})
