from __future__ import annotations

from app.extensions import db
from app.models import (
    Brand,
    ExtractedEntity,
    ExtractionRun,
    FieldEvidence,
    RawRouterRecord,
    RouterCommerceLink,
    RouterEditorial,
    RouterFirmwareSupport,
    RouterModel,
    RouterScore,
    SourcePage,
    SourceSite,
)
from app.services.ingestion.raw_ingestion_service import create_raw_router_record, create_source_page
from app.services.normalize.normalize_router_records import normalize_raw_router_record


SOURCE_PAGES = [
    {
        "site_key": "asus-official",
        "site_name": "ASUS Official",
        "site_type": "official",
        "page_url": "https://www.asus.com/router/rt-be88u",
        "page_type": "product",
        "external_id": "rt-be88u",
        "title": "RT-BE88U",
    },
    {
        "site_key": "openwrt",
        "site_name": "OpenWrt",
        "site_type": "firmware",
        "page_url": "https://openwrt.org/toh/asus/rt-be88u",
        "page_type": "firmware",
        "external_id": "rt-be88u-openwrt",
        "title": "OpenWrt RT-BE88U",
    },
    {
        "site_key": "tplink-official",
        "site_name": "TP-Link Official",
        "site_type": "official",
        "page_url": "https://www.tp-link.com/deco-be65",
        "page_type": "product",
        "external_id": "deco-be65",
        "title": "Deco BE65",
    },
    {
        "site_key": "smallnetbuilder",
        "site_name": "SmallNetBuilder",
        "site_type": "review",
        "page_url": "https://www.smallnetbuilder.com/deco-be65-review",
        "page_type": "review",
        "external_id": "deco-be65-review",
        "title": "Deco BE65 Review",
    },
    {
        "site_key": "netgear-official",
        "site_name": "NETGEAR Official",
        "site_type": "official",
        "page_url": "https://www.netgear.com/rs700s",
        "page_type": "product",
        "external_id": "rs700s",
        "title": "RS700S",
    },
    {
        "site_key": "jd",
        "site_name": "JD",
        "site_type": "commerce",
        "page_url": "https://item.jd.com/rs700s.html",
        "page_type": "product",
        "external_id": "rs700s-jd",
        "title": "RS700S 京东",
    },
]


RAW_ROUTER_RECORDS = [
    {
        "site_key": "asus-official",
        "page_url": "https://www.asus.com/router/rt-be88u",
        "source_url": "https://www.asus.com/router/rt-be88u",
        "record_type": "router_model",
        "external_record_id": "rt-be88u",
        "brand_text": "ASUS",
        "series_text": "RT",
        "model_text": "RT-BE88U",
        "title_text": "ASUS RT-BE88U",
        "cpu_text": "Broadcom BCM4916",
        "price_text": "1999",
        "raw_data_json": {"wifi_generation_main": "WiFi 7", "ram_mb": 1024, "flash_mb": 256},
    },
    {
        "site_key": "tplink-official",
        "page_url": "https://www.tp-link.com/deco-be65",
        "source_url": "https://www.tp-link.com/deco-be65",
        "record_type": "router_model",
        "external_record_id": "deco-be65",
        "brand_text": "TP-Link",
        "series_text": "Deco",
        "model_text": "Deco BE65",
        "title_text": "TP-Link Deco BE65",
        "cpu_text": "Qualcomm IPQ5322",
        "price_text": "1499",
        "raw_data_json": {"wifi_generation_main": "WiFi 7", "ram_mb": 512, "flash_mb": 128},
    },
    {
        "site_key": "netgear-official",
        "page_url": "https://www.netgear.com/rs700s",
        "source_url": "https://www.netgear.com/rs700s",
        "record_type": "router_model",
        "external_record_id": "rs700s",
        "brand_text": "NETGEAR",
        "series_text": "Nighthawk",
        "model_text": "RS700S",
        "title_text": "NETGEAR Nighthawk RS700S",
        "cpu_text": "Qualcomm IPQ9574",
        "price_text": "2499",
        "raw_data_json": {"wifi_generation_main": "WiFi 7", "ram_mb": 1024, "flash_mb": 512},
    },
    {
        "site_key": "asus-official",
        "page_url": "https://www.asus.com/router/rt-be88u",
        "source_url": "https://www.asus.com/router/gt-ax6000",
        "record_type": "router_model",
        "external_record_id": "gt-ax6000",
        "brand_text": "ASUS",
        "series_text": "ROG",
        "model_text": "GT-AX6000",
        "title_text": "ASUS ROG GT-AX6000",
        "cpu_text": "Broadcom BCM4912",
        "price_text": "1299",
        "raw_data_json": {"wifi_generation_main": "WiFi 6", "ram_mb": 1024, "flash_mb": 256},
    },
]


ROUTER_ENRICHMENTS = {
    "asus-rt-be88u": {
        "scores": {"cpu_score": 92.5, "signal_score": 88.0, "overall_score": 90.1, "value_score": 82.0},
        "editorial": {"short_recommendation": "适合高带宽与插件玩法"},
        "firmware": {"firmware_type": "openwrt", "support_status": "community", "support_url": "https://openwrt.org/toh/asus/rt-be88u"},
        "commerce": {"merchant": "jd", "link_type": "listing", "url": "https://item.jd.com/rt-be88u.html", "last_seen_price_cny": 1999},
    },
    "tp-link-deco-be65": {
        "scores": {"cpu_score": 84.0, "signal_score": 86.5, "overall_score": 85.0, "value_score": 87.0},
        "editorial": {"short_recommendation": "适合大户型 mesh 覆盖"},
        "firmware": {"firmware_type": "official_mod", "support_status": "supported", "support_url": "https://www.tp-link.com/deco-be65"},
        "commerce": {"merchant": "jd", "link_type": "listing", "url": "https://item.jd.com/deco-be65.html", "last_seen_price_cny": 1499},
    },
    "netgear-rs700s": {
        "scores": {"cpu_score": 94.0, "signal_score": 90.0, "overall_score": 91.3, "value_score": 74.0},
        "editorial": {"short_recommendation": "顶级性能，价格偏高"},
        "firmware": {"firmware_type": "openwrt", "support_status": "experimental", "support_url": "https://forum.openwrt.org/"},
        "commerce": {"merchant": "jd", "link_type": "listing", "url": "https://item.jd.com/rs700s.html", "last_seen_price_cny": 2499},
    },
    "asus-gt-ax6000": {
        "scores": {"cpu_score": 88.0, "signal_score": 87.0, "overall_score": 87.4, "value_score": 90.0},
        "editorial": {"short_recommendation": "经典高性价比性能旗舰"},
        "firmware": {"firmware_type": "merlin", "support_status": "supported", "support_url": "https://www.asuswrt-merlin.net/"},
        "commerce": {"merchant": "jd", "link_type": "listing", "url": "https://item.jd.com/gt-ax6000.html", "last_seen_price_cny": 1299},
    },
}


def _page_id_by_url(url: str) -> int:
    page = SourcePage.query.filter_by(page_url=url).first()
    if page is None:
        raise ValueError(f"missing source page for url {url}")
    return page.id


def _create_seed_source_pages() -> None:
    for payload in SOURCE_PAGES:
        if SourcePage.query.filter_by(page_url=payload["page_url"]).first() is None:
            create_source_page(payload)


def _create_seed_raw_records() -> list[int]:
    created_ids: list[int] = []
    for payload in RAW_ROUTER_RECORDS:
        source_page_id = _page_id_by_url(payload["page_url"])
        raw_record = RawRouterRecord.query.filter_by(
            source_page_id=source_page_id,
            external_record_id=payload["external_record_id"],
        ).first()
        if raw_record is None:
            raw_record = create_raw_router_record(
                {
                    **payload,
                    "source_page_id": source_page_id,
                }
            )
        created_ids.append(raw_record.id)
    return created_ids


def _enrich_router(router: RouterModel) -> None:
    enrichment = ROUTER_ENRICHMENTS[router.slug]

    if router.scores is None:
        db.session.add(
            RouterScore(
                router_model_id=router.id,
                **enrichment["scores"],
            )
        )
    else:
        for key, value in enrichment["scores"].items():
            setattr(router.scores, key, value)

    router.cpu_score_cached = enrichment["scores"]["cpu_score"]
    router.signal_score = enrichment["scores"]["signal_score"]
    router.overall_score = enrichment["scores"]["overall_score"]
    router.value_score = enrichment["scores"]["value_score"]

    if router.editorial is None:
        db.session.add(
            RouterEditorial(
                router_model_id=router.id,
                short_recommendation=enrichment["editorial"]["short_recommendation"],
            )
        )

    firmware = RouterFirmwareSupport.query.filter_by(
        router_model_id=router.id,
        firmware_type=enrichment["firmware"]["firmware_type"],
    ).first()
    if firmware is None:
        db.session.add(
            RouterFirmwareSupport(
                router_model_id=router.id,
                **enrichment["firmware"],
            )
        )

    commerce = RouterCommerceLink.query.filter_by(
        router_model_id=router.id,
        merchant=enrichment["commerce"]["merchant"],
        link_type=enrichment["commerce"]["link_type"],
    ).first()
    if commerce is None:
        db.session.add(
            RouterCommerceLink(
                router_model_id=router.id,
                **enrichment["commerce"],
            )
        )


def _seed_extraction_and_evidence() -> None:
    page = SourcePage.query.filter(SourcePage.page_url.like("%rt-be88u%")).first()
    router = RouterModel.query.filter_by(slug="asus-rt-be88u").first()
    if page is None or router is None:
        return

    extraction_run = ExtractionRun.query.filter_by(source_page_id=page.id, extractor_version="seed-v1").first()
    if extraction_run is None:
        extraction_run = ExtractionRun(
            source_page_id=page.id,
            extractor_type="llm",
            extractor_version="seed-v1",
            model_name="demo-llm",
            prompt_version="router-seed-1",
            status="completed",
        )
        db.session.add(extraction_run)
        db.session.flush()

    extracted = ExtractedEntity.query.filter_by(
        extraction_run_id=extraction_run.id,
        entity_type="router_model",
        entity_key="asus-rt-be88u",
    ).first()
    if extracted is None:
        db.session.add(
            ExtractedEntity(
                extraction_run_id=extraction_run.id,
                entity_type="router_model",
                entity_key="asus-rt-be88u",
                data_json={"slug": "asus-rt-be88u", "price_cny": 1999},
                confidence_score=0.96,
            )
        )

    evidence = FieldEvidence.query.filter_by(
        entity_type="router_model",
        entity_id=router.id,
        field_name="price_cny",
        source_page_id=page.id,
    ).first()
    if evidence is None:
        db.session.add(
            FieldEvidence(
                entity_type="router_model",
                entity_id=router.id,
                field_name="price_cny",
                source_page_id=page.id,
                extraction_run_id=extraction_run.id,
                raw_value="1999",
                normalized_value="1999",
                confidence_score=0.99,
                is_selected=True,
            )
        )


def seed_demo_data(reset: bool = False) -> dict:
    if reset:
        db.drop_all()
        db.create_all()

    _create_seed_source_pages()
    raw_record_ids = _create_seed_raw_records()

    normalized_results = [normalize_raw_router_record(raw_record_id) for raw_record_id in raw_record_ids]

    for router in RouterModel.query.order_by(RouterModel.id.asc()).all():
        if router.slug in ROUTER_ENRICHMENTS:
            _enrich_router(router)

    _seed_extraction_and_evidence()
    db.session.commit()

    return {
        "brands": Brand.query.count(),
        "routers": RouterModel.query.count(),
        "raw_router_records": RawRouterRecord.query.count(),
        "source_sites": SourceSite.query.count(),
        "normalized_results": normalized_results,
    }
