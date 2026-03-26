from __future__ import annotations

from apiflask import APIBlueprint

from app.api.schemas import MetaFiltersResponse
from app.services.query.router_filters_service import get_router_filter_metadata


meta_bp = APIBlueprint("meta_v2", __name__, tag="Meta")


@meta_bp.get("/api/router-filters")
@meta_bp.get("/api/meta/filters")
@meta_bp.output(MetaFiltersResponse)
def get_filters():
    return get_router_filter_metadata()
