def test_normalize_raw_router_record_upserts_catalog_entities(db_session):
    from app.models import RawRouterRecord, SourcePage, SourceSite
    from app.services.normalize.normalize_router_records import normalize_raw_router_record

    source_site = SourceSite(site_key="asus-official", site_name="ASUS Official", site_type="official")
    db_session.add(source_site)
    db_session.commit()

    source_page = SourcePage(
        source_site_id=source_site.id,
        page_url="https://www.asus.com/router/rt-be88u",
        page_type="product",
        external_id="rt-be88u",
        title="RT-BE88U",
    )
    db_session.add(source_page)
    db_session.commit()

    raw_record = RawRouterRecord(
        source_page_id=source_page.id,
        source_site_id=source_site.id,
        source_url=source_page.page_url,
        brand_text="ASUS",
        model_text="RT-BE88U",
        title_text="ASUS RT-BE88U",
        cpu_text="Broadcom BCM4916",
        price_text="1999",
        raw_data_json={
            "wifi_generation_main": "WiFi 7",
            "ram_mb": 1024,
            "flash_mb": 256,
        },
    )
    db_session.add(raw_record)
    db_session.commit()

    result = normalize_raw_router_record(raw_record.id)
    second = normalize_raw_router_record(raw_record.id)

    assert result["brand_id"] == second["brand_id"]
    assert result["router_model_id"] == second["router_model_id"]
    assert result["cpu_chip_id"] == second["cpu_chip_id"]

    from app.models import Brand, CpuChip, RouterModel, RouterSourceLink, RouterSpec

    assert Brand.query.count() == 1
    assert CpuChip.query.count() == 1
    assert RouterModel.query.count() == 1
    assert RouterSpec.query.count() == 1
    assert RouterSourceLink.query.count() == 1
