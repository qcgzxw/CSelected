from datetime import UTC, date, datetime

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
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice, RouterSpec

    brand = Brand(
        slug="asus",
        name_cn="华硕",
        name_en="ASUS",
        display_name="ASUS",
        official_site="https://www.asus.com",
        logo_url="https://example.com/asus.svg",
        country_code="TW",
        brand_tier="premium",
        intro_short="华硕路由器",
        intro_full="ASUS brand introduction for router selection",
        sort_order=1,
    )
    cpu = Cpu(
        slug="bcm4916",
        vendor="Broadcom",
        model_name="BCM4916",
        display_name="Broadcom BCM4916",
        architecture="ARMv8",
        core_count=4,
        thread_count=4,
        base_freq_ghz=2.0,
        boost_freq_ghz=2.6,
        process_nm=16,
        launch_date=date(2024, 1, 1),
        single_core_score=520,
        multi_core_score=1810,
        score_source="public benchmark aggregate",
        score_date=date(2024, 1, 15),
        intro_short="适合路由器场景的 Broadcom SoC",
        intro_full="Broadcom BCM4916 is a router-focused platform used in high-end home networking devices.",
    )
    db_session.add_all([brand, cpu])
    db_session.flush()

    router = Router(
        brand=brand,
        cpu=cpu,
        slug="asus-rt-be88u",
        model_name="RT-BE88U",
        display_name="ASUS RT-BE88U",
        normalized_model="RTBE88U",
        series_name="RT",
        product_type="router",
        positioning="flagship",
        market_status="active",
        release_date=date(2024, 1, 1),
        cover_image_url="https://example.com/asus-rt-be88u.jpg",
        hero_summary="高端三频旗舰",
        is_recommended=True,
        is_featured=True,
    )
    db_session.add(router)
    db_session.flush()

    db_session.add(
        RouterSpec(
            router=router,
            wifi_generation="WiFi 7",
            wireless_be=True,
            band_count=3,
            supports_24ghz=True,
            supports_5ghz=True,
            supports_6ghz=True,
            supports_mlo=True,
            supports_320mhz=True,
            rate_24_mbps=1148,
            rate_5_mbps=5760,
            rate_6_mbps=5760,
            cpu_model_text="Broadcom BCM4916",
            cpu_cores=4,
            cpu_threads=4,
            cpu_freq_ghz=2.0,
            ram_mb=1024,
            flash_mb=256,
            storage_mb=0,
            wan_ports=1,
            lan_ports=4,
            wan_lan_combo_ports=0,
            port_1g_count=4,
            port_2_5g_count=0,
            port_5g_count=0,
            port_10g_count=1,
            usb_ports=2,
            usb_2_count=1,
            usb_3_count=1,
            antenna_count=8,
            antenna_type="external",
            max_theoretical_devices=128,
            recommended_area_m2_min=80,
            recommended_area_m2_max=160,
            mesh_support=True,
            ipv6_support=True,
            link_aggregation_support=True,
            dual_wan_support=True,
            vpn_support=True,
            adblock_support=True,
            parental_control_support=True,
            app_control_support=True,
            flashable_status="community",
        )
    )
    db_session.add_all(
        [
            RouterPrice(
                router=router,
                price_type="new",
                merchant="jd",
                channel="listing",
                product_url="https://item.jd.com/rt-be88u.html",
                affiliate_url="https://union.jd.com/rt-be88u",
                price_cny=1999,
                captured_at=datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                is_current=True,
            ),
            RouterPrice(
                router=router,
                price_type="used",
                merchant="jd",
                channel="second_hand",
                product_url="https://item.jd.com/rt-be88u-used.html",
                affiliate_url="https://union.jd.com/rt-be88u-used",
                price_cny=1350,
                captured_at=datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                is_current=True,
            ),
        ]
    )
    db_session.add_all(
        [
            RouterHighlight(router=router, key="wifi7", label="WiFi 7", sort_order=1),
            RouterHighlight(router=router, key="port_2_5g", label="2.5G 网口", sort_order=2),
            RouterHighlight(router=router, key="port_10g", label="10G 网口", sort_order=3),
            RouterHighlight(router=router, key="usb3", label="USB 3.0", sort_order=4),
        ]
    )
    db_session.commit()

    return {
        "brand": brand,
        "cpu": cpu,
        "router": router,
    }
