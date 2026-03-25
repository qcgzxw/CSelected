import pytest


@pytest.fixture
def app():
    from app import create_app

    app = create_app("app.config.TestingConfig")
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def cli_runner(app):
    return app.test_cli_runner()


@pytest.fixture
def db_session(app):
    from app.extensions import db

    db.create_all()
    try:
        yield db.session
    finally:
        db.session.remove()
        db.drop_all()


@pytest.fixture
def sample_catalog_data(db_session):
    from app.models import (
        Brand,
        CpuAlias,
        CpuChip,
        RouterCommerceLink,
        RouterEditorial,
        RouterFirmwareSupport,
        RouterModel,
        RouterScore,
        RouterSeries,
        RouterSourceLink,
        RouterSpec,
        SourcePage,
        SourceSite,
    )

    brand = Brand(
        slug="asus",
        name_cn="华硕",
        name_en="ASUS",
        display_name="ASUS",
        official_site="https://www.asus.com",
        logo_url="https://example.com/asus.svg",
        country_code="TW",
        brand_tier="premium",
    )
    series = RouterSeries(
        brand=brand,
        slug="rt",
        name="RT",
        display_name="RT Series",
    )
    cpu = CpuChip(
        slug="bcm4916",
        vendor="Broadcom",
        model_name="BCM4916",
        display_name="Broadcom BCM4916",
        architecture="ARMv8",
        core_count=4,
        thread_count=4,
        base_freq_ghz=2.0,
        max_freq_ghz=2.6,
        process_nm=16,
        cpu_score=92.5,
        tier_rank=12,
        launch_year=2024,
    )
    source_site = SourceSite(site_key="asus-official", site_name="ASUS Official", site_type="official")
    db_session.add_all([brand, series, cpu, source_site])
    db_session.commit()

    db_session.add(CpuAlias(cpu_chip_id=cpu.id, alias_name="BCM4916", alias_type="primary", is_primary=True))
    db_session.commit()

    source_page = SourcePage(
        source_site_id=source_site.id,
        page_url="https://www.asus.com/router/rt-be88u",
        page_type="product",
        title="RT-BE88U",
    )
    db_session.add(source_page)
    db_session.commit()

    router = RouterModel(
        brand_id=brand.id,
        series_id=series.id,
        cpu_chip_id=cpu.id,
        slug="asus-rt-be88u",
        model_name="RT-BE88U",
        display_name="ASUS RT-BE88U",
        normalized_model="RTBE88U",
        product_type="router",
        market_status="active",
        wifi_generation_main="WiFi 7",
        band_count=3,
        price_cny=1999,
        mesh_support=True,
        usb_support=True,
        flashable_status_cached="community",
        cpu_score_cached=92.5,
        signal_score=88.0,
        overall_score=90.1,
        value_score=82.0,
        release_year=2024,
        hero_summary="高端三频旗舰",
        is_recommended=True,
    )
    db_session.add(router)
    db_session.commit()

    db_session.add(
        RouterSpec(
            router_model_id=router.id,
            ram_mb=1024,
            flash_mb=256,
            port_10g_count=1,
        )
    )
    db_session.add(
        RouterScore(
            router_model_id=router.id,
            cpu_score=92.5,
            signal_score=88.0,
            overall_score=90.1,
        )
    )
    db_session.add(
        RouterEditorial(
            router_model_id=router.id,
            short_recommendation="适合高带宽与插件玩法",
            pros_json=["性能强", "接口丰富"],
            cons_json=["价格偏高"],
        )
    )
    db_session.add(
        RouterFirmwareSupport(
            router_model_id=router.id,
            firmware_type="openwrt",
            support_status="community",
            support_url="https://openwrt.org/toh/asus/rt-be88u",
        )
    )
    db_session.add(
        RouterCommerceLink(
            router_model_id=router.id,
            merchant="jd",
            link_type="listing",
            url="https://item.jd.com/rt-be88u.html",
            affiliate_url="https://union.jd.com/rt-be88u",
            last_seen_price_cny=1999,
        )
    )
    db_session.add(
        RouterSourceLink(
            router_model_id=router.id,
            source_page_id=source_page.id,
            link_role="official",
            is_primary=True,
            trust_score=1.0,
        )
    )
    db_session.commit()

    return {
        "brand": brand,
        "cpu": cpu,
        "router": router,
    }
