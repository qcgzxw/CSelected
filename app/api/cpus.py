from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import error_response, ok_item, ok_items
from app.services.query.cpu_query_service import (
    get_cpu_by_slug,
    list_cpus,
    serialize_cpu,
    serialize_cpu_routers,
)


cpus_bp = Blueprint("cpus_v2", __name__)


@cpus_bp.get("/api/cpus")
def get_cpus():
    return get_cpu_rankings()


@cpus_bp.get("/api/cpus/rankings")
def get_cpu_rankings():
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    score_type = request.args.get("score_type", "single")
    if score_type not in {"single", "multi"}:
        return error_response("BAD_REQUEST", "invalid score_type", 400)
    pagination = list_cpus(page=page, per_page=per_page, score_type=score_type)
    return ok_items(
        [serialize_cpu(cpu) for cpu in pagination.items],
        {
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
            "score_type": score_type,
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
    items = serialize_cpu_routers(cpu)
    return ok_items(items, {"total": len(items)})
