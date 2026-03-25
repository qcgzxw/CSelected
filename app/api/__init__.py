from __future__ import annotations

from flask import Blueprint, request
from sqlalchemy.orm import joinedload

from app.api.brands import brands_bp
from app.api.cpus import cpus_bp
from app.api.docs import docs_bp
from app.api.meta import meta_bp
from app.api.routers import routers_bp
from app.api.responses import ok_items
from app.models import Router
from app.services.query.router_query_service import load_router_context, serialize_router_list_item

__all__ = [
    "brands_bp",
    "docs_bp",
    "rankings_bp",
    "meta_bp",
    "cpus_bp",
    "routers_bp",
]


def _build_rankings_blueprint():
    rankings = Blueprint("rankings_v2", __name__)

    def _overall_score(router: Router) -> float | None:
        if router.cpu and router.cpu.multi_core_score is not None:
            return round(float(router.cpu.multi_core_score) / 20 - 0.4, 1)
        return None

    def _signal_score(router: Router) -> float | None:
        spec = router.specs
        if spec is None:
            return None
        return float(
            (spec.band_count or 0) * 20
            + (spec.port_2_5g_count or 0) * 5
            + (spec.port_10g_count or 0) * 10
            + (5 if spec.mesh_support else 0)
        )

    def _cpu_score(router: Router) -> float | None:
        if router.cpu and router.cpu.single_core_score is not None:
            return float(router.cpu.single_core_score)
        return None

    def _value_score(router: Router) -> float | None:
        return _overall_score(router)

    def _score_for(router: Router, rank_type: str) -> tuple[str, float | None]:
        if rank_type == "signal":
            return "signal_score", _signal_score(router)
        if rank_type == "cpu":
            return "cpu_score", _cpu_score(router)
        if rank_type == "value":
            return "value_score", _value_score(router)
        return "overall_score", _overall_score(router)

    @rankings.get("/api/rankings/routers")
    def get_router_rankings():
        rank_type = request.args.get("type", "overall")
        limit = min(request.args.get("limit", 10, type=int), 100)
        routers = (
            Router.query.options(
                joinedload(Router.brand),
                joinedload(Router.cpu),
                joinedload(Router.specs),
            )
            .all()
        )
        scored = []
        for router in routers:
            score_field, score_value = _score_for(router, rank_type)
            scored.append((score_value or 0, router, score_field, score_value))
        scored.sort(key=lambda item: (item[0], item[1].id), reverse=True)
        selected = [item[1] for item in scored[:limit]]
        price_map, highlight_map = load_router_context(selected)
        items = []
        for _, router, score_field, score_value in scored[:limit]:
            item = serialize_router_list_item(
                router,
                price_map=price_map.get(router.id),
                highlights=highlight_map.get(router.id),
            )
            item[score_field] = score_value
            items.append(item)
        return ok_items(items, {"total": len(items), "limit": limit, "type": rank_type})

    return rankings


rankings_bp = _build_rankings_blueprint()
