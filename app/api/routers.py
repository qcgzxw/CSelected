from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import error_response, ok_item, ok_items
from app.services.query.router_query_service import (
    get_router_by_slug,
    list_routers,
    serialize_router_detail,
    serialize_router_list_item,
)


routers_bp = Blueprint("routers_v2", __name__)


@routers_bp.get("/api/routers")
def get_routers():
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    brand = request.args.get("brand")

    pagination = list_routers(page=page, per_page=per_page, brand_slug=brand)
    return ok_items(
        [serialize_router_list_item(router) for router in pagination.items],
        {
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
        },
    )


@routers_bp.get("/api/routers/<slug>")
def get_router_detail(slug: str):
    router = get_router_by_slug(slug)
    if router is None:
        return error_response("NOT_FOUND", "router not found", 404)

    return ok_item(serialize_router_detail(router))


@routers_bp.get("/api/routers/compare")
def compare_routers():
    slugs = [slug.strip() for slug in request.args.get("slugs", "").split(",") if slug.strip()]
    routers = [get_router_by_slug(slug) for slug in slugs]
    items = [serialize_router_detail(router) for router in routers if router is not None]
    return ok_items(items, {"total": len(items)})
