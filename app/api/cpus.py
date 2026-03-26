from __future__ import annotations

from apiflask import APIBlueprint, abort

from app.api.schemas import CPUDetailResponse, CPUListResponse, CPURankingsQuery, RouterListResponse
from app.services.query.cpu_query_service import get_cpu_by_slug, list_cpus, serialize_cpu, serialize_cpu_routers


cpus_bp = APIBlueprint("cpus_v2", __name__, tag="CPUs")


@cpus_bp.get("/api/cpus")
@cpus_bp.get("/api/cpus/rankings")
@cpus_bp.input(CPURankingsQuery, location="query")
@cpus_bp.output(CPUListResponse)
def get_cpu_rankings(query_data):
    pagination = list_cpus(
        page=query_data["page"],
        per_page=query_data["per_page"],
        score_type=query_data["score_type"],
    )
    return {
        "items": [serialize_cpu(cpu) for cpu in pagination.items],
        "meta": {
            "page": pagination.page,
            "page_size": query_data["per_page"],
            "pages": pagination.pages,
            "total": pagination.total,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
            "score_type": query_data["score_type"],
        },
    }


@cpus_bp.get("/api/cpus/<string:slug>")
@cpus_bp.output(CPUDetailResponse)
def get_cpu_detail(slug: str):
    cpu = get_cpu_by_slug(slug)
    if cpu is None:
        abort(404, message="cpu not found")
    return serialize_cpu(cpu)


@cpus_bp.get("/api/cpus/<string:slug>/routers")
@cpus_bp.output(RouterListResponse)
def get_cpu_routers(slug: str):
    cpu = get_cpu_by_slug(slug)
    if cpu is None:
        abort(404, message="cpu not found")
    items = serialize_cpu_routers(cpu)
    return {"items": items, "meta": {"total": len(items)}}
