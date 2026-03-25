from __future__ import annotations

from flask import Blueprint

from app.api.responses import ok_item
from app.services.query.router_filters_service import get_router_filter_metadata


meta_bp = Blueprint("meta_v2", __name__)


@meta_bp.get("/api/router-filters")
@meta_bp.get("/api/meta/filters")
def get_filters():
    return ok_item(get_router_filter_metadata())
