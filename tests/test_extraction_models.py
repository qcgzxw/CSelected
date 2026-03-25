import pytest
from sqlalchemy.exc import IntegrityError


def test_extracted_entity_requires_unique_entity_key_per_run(db_session):
    from app.models import ExtractedEntity, ExtractionRun, SourcePage, SourceSite

    site = SourceSite(site_key="tp-link-official", site_name="TP-Link Official", site_type="official")
    db_session.add(site)
    db_session.commit()

    page = SourcePage(
        source_site_id=site.id,
        page_url="https://www.tp-link.com/ax6000",
        page_type="product",
    )
    db_session.add(page)
    db_session.commit()

    run = ExtractionRun(
        source_page_id=page.id,
        extractor_type="llm",
        extractor_version="v1",
        model_name="gpt-x",
        prompt_version="router-extract-1",
        status="completed",
    )
    db_session.add(run)
    db_session.commit()

    first = ExtractedEntity(
        extraction_run_id=run.id,
        entity_type="router_model",
        entity_key="tplink-ax6000",
        data_json={"model": "AX6000"},
    )
    second = ExtractedEntity(
        extraction_run_id=run.id,
        entity_type="router_model",
        entity_key="tplink-ax6000",
        data_json={"model": "AX6000 duplicate"},
    )
    db_session.add(first)
    db_session.commit()

    db_session.add(second)
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_field_evidence_links_catalog_field_to_source_page(db_session):
    from app.models import Brand, FieldEvidence, RouterModel, SourcePage, SourceSite

    site = SourceSite(site_key="openwrt", site_name="OpenWrt", site_type="firmware")
    db_session.add(site)
    db_session.commit()

    page = SourcePage(
        source_site_id=site.id,
        page_url="https://openwrt.org/toh/asus/rt-be88u",
        page_type="firmware",
    )
    brand = Brand(slug="asus", name_cn="华硕", display_name="ASUS")
    db_session.add_all([page, brand])
    db_session.commit()

    router = RouterModel(
        brand_id=brand.id,
        slug="asus-rt-be88u",
        model_name="RT-BE88U",
        display_name="ASUS RT-BE88U",
        product_type="router",
    )
    db_session.add(router)
    db_session.commit()

    evidence = FieldEvidence(
        entity_type="router_model",
        entity_id=router.id,
        field_name="flashable_status_cached",
        source_page_id=page.id,
        raw_value="Supported by OpenWrt snapshots",
        normalized_value="community",
        confidence_score=0.91,
        is_selected=True,
    )
    db_session.add(evidence)
    db_session.commit()

    assert evidence.source_page_id == page.id
    assert evidence.entity_id == router.id
