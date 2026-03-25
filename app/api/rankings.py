from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import ok_items
from app.services.query.ranking_service import list_ranked_routers


rankings_bp = Blueprint("rankings_v2", __name__)


@rankings_bp.get("/api/rankings/routers")
def get_router_rankings():
    rank_type = request.args.get("type", "overall")
    limit = min(request.args.get("limit", 10, type=int), 100)
    items = list_ranked_routers(rank_type=rank_type, limit=limit)
    return ok_items(items, {"total": len(items), "limit": limit, "type": rank_type})
