from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import error_response, ok_item, ok_items
from app.models import RouterModel
from app.services.query.cpu_query_service import get_cpu_by_slug, list_cpus, serialize_cpu
from app.services.query.router_query_service import serialize_router_list_item


cpus_bp = Blueprint("cpus_v2", __name__)


@cpus_bp.get("/api/cpus")
def get_cpus():
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    pagination = list_cpus(page=page, per_page=per_page)
    return ok_items(
        [serialize_cpu(cpu) for cpu in pagination.items],
        {
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
        },
    )


@cpus_bp.get("/api/cpus/<slug>")
def get_cpu_detail(slug: str):
    cpu = get_cpu_by_slug(slug)
    if cpu is None:
        return error_response("NOT_FOUND", "cpu not found", 404)
    return ok_item(serialize_cpu(cpu))


@cpus_bp.get("/api/cpus/<slug>/routers")
def get_cpu_routers(slug: str):
    cpu = get_cpu_by_slug(slug)
    if cpu is None:
        return error_response("NOT_FOUND", "cpu not found", 404)
    routers = RouterModel.query.filter_by(cpu_chip_id=cpu.id).order_by(RouterModel.id.asc()).all()
    items = [serialize_router_list_item(router) for router in routers]
    return ok_items(items, {"total": len(items)})
