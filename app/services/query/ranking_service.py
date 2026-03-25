from __future__ import annotations

from sqlalchemy.orm import joinedload

from app.models import RouterModel
from app.services.query.router_query_service import serialize_router_list_item


def list_ranked_routers(rank_type: str, limit: int):
    column = RouterModel.overall_score
    if rank_type == "signal":
        column = RouterModel.signal_score
    elif rank_type == "cpu":
        column = RouterModel.cpu_score_cached
    elif rank_type == "value":
        column = RouterModel.value_score

    routers = (
        RouterModel.query.options(
            joinedload(RouterModel.brand),
            joinedload(RouterModel.series),
            joinedload(RouterModel.cpu_chip),
        )
        .order_by(column.desc().nullslast(), RouterModel.id.desc())
        .limit(limit)
        .all()
    )

    return [serialize_router_list_item(router) for router in routers]
