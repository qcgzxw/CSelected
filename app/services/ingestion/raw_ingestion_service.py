from __future__ import annotations

from app.extensions import db
from app.models import RawRouterRecord, SourcePage, SourceSite


def get_or_create_source_site(site_key: str, site_name: str, site_type: str) -> SourceSite:
    source_site = SourceSite.query.filter_by(site_key=site_key).first()
    if source_site is None:
        source_site = SourceSite(
            site_key=site_key,
            site_name=site_name,
            site_type=site_type,
        )
        db.session.add(source_site)
        db.session.flush()
    return source_site


def create_source_page(payload: dict) -> SourcePage:
    source_site = get_or_create_source_site(
        site_key=payload["site_key"],
        site_name=payload["site_name"],
        site_type=payload["site_type"],
    )
    source_page = SourcePage(
        source_site_id=source_site.id,
        page_url=payload["page_url"],
        page_type=payload["page_type"],
        external_id=payload.get("external_id"),
        title=payload.get("title"),
        payload_json=payload.get("payload_json"),
    )
    db.session.add(source_page)
    db.session.commit()
    return source_page


def create_raw_router_record(payload: dict) -> RawRouterRecord:
    source_site = SourceSite.query.filter_by(site_key=payload["site_key"]).first()
    if source_site is None:
        raise ValueError("source site does not exist")

    raw_record = RawRouterRecord(
        source_page_id=payload["source_page_id"],
        source_site_id=source_site.id,
        source_url=payload["source_url"],
        record_type=payload.get("record_type", "router_model"),
        external_record_id=payload.get("external_record_id"),
        brand_text=payload.get("brand_text"),
        series_text=payload.get("series_text"),
        model_text=payload.get("model_text"),
        title_text=payload.get("title_text"),
        cpu_text=payload.get("cpu_text"),
        price_text=payload.get("price_text"),
        raw_data_json=payload.get("raw_data_json"),
    )
    db.session.add(raw_record)
    db.session.commit()
    return raw_record
