from __future__ import annotations

from flask import Blueprint, request

from app.api.responses import ok_item, ok_items
from app.services.ingestion.raw_ingestion_service import create_raw_router_record, create_source_page
from app.services.normalize.normalize_router_records import normalize_raw_router_record


ingestion_bp = Blueprint("ingestion_v2", __name__)


@ingestion_bp.post("/api/ingestion/source-pages")
def post_source_page():
    source_page = create_source_page(request.get_json(force=True))
    return ok_item(
        {
            "id": source_page.id,
            "source_site_id": source_page.source_site_id,
            "site_key": source_page.source_site.site_key,
            "page_type": source_page.page_type,
            "page_url": source_page.page_url,
        },
        201,
    )


@ingestion_bp.post("/api/ingestion/raw-router-records")
def post_raw_router_record():
    raw_record = create_raw_router_record(request.get_json(force=True))
    return ok_item(
        {
            "id": raw_record.id,
            "source_page_id": raw_record.source_page_id,
            "brand_text": raw_record.brand_text,
            "model_text": raw_record.model_text,
        },
        201,
    )


@ingestion_bp.post("/api/ingestion/normalize")
def post_normalize():
    payload = request.get_json(force=True)
    raw_record_ids = payload.get("raw_record_ids", [])
    results = [normalize_raw_router_record(raw_record_id) for raw_record_id in raw_record_ids]
    return ok_items(results, {"total": len(results)})
