from __future__ import annotations

from datetime import UTC, date, datetime

from app.extensions import db
from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice, RouterSpec


BRANDS = [
    {
        "slug": "asus",
        "name_cn": "华硕",
        "name_en": "ASUS",
        "display_name": "ASUS",
        "official_site": "https://www.asus.com",
        "logo_url": "https://example.com/logos/asus.svg",
        "country_code": "TW",
        "brand_tier": "premium",
        "intro_short": "华硕路由器",
        "intro_full": "ASUS covers everything from high-end gaming routers to dependable home mesh systems.",
        "sort_order": 1,
        "is_active": True,
    },
    {
        "slug": "tp-link",
        "name_cn": "TP-Link",
        "name_en": "TP-Link",
        "display_name": "TP-Link",
        "official_site": "https://www.tp-link.com",
        "logo_url": "https://example.com/logos/tplink.svg",
        "country_code": "CN",
        "brand_tier": "mainstream",
        "intro_short": "TP-Link 路由器",
        "intro_full": "TP-Link has a wide catalog spanning budget mesh kits and feature-rich WiFi 7 routers.",
        "sort_order": 2,
        "is_active": True,
    },
    {
        "slug": "netgear",
        "name_cn": "网件",
        "name_en": "NETGEAR",
        "display_name": "NETGEAR",
        "official_site": "https://www.netgear.com",
        "logo_url": "https://example.com/logos/netgear.svg",
        "country_code": "US",
        "brand_tier": "premium",
        "intro_short": "NETGEAR 路由器",
        "intro_full": "NETGEAR focuses on premium wireless hardware with strong wired connectivity options.",
        "sort_order": 3,
        "is_active": True,
    },
]


CPUS = [
    {
        "slug": "bcm4916",
        "vendor": "Broadcom",
        "model_name": "BCM4916",
        "display_name": "Broadcom BCM4916",
        "architecture": "ARMv8",
        "core_count": 4,
        "thread_count": 4,
        "base_freq_ghz": 2.0,
        "boost_freq_ghz": 2.6,
        "process_nm": 16,
        "launch_date": date(2024, 1, 1),
        "single_core_score": 520,
        "multi_core_score": 1810,
        "score_source": "public benchmark aggregate",
        "score_date": date(2024, 1, 15),
        "intro_short": "适合路由器场景的 Broadcom SoC",
        "intro_full": "Broadcom BCM4916 targets high-end router designs that need strong wired and wireless throughput.",
        "is_active": True,
    },
    {
        "slug": "bcm4912",
        "vendor": "Broadcom",
        "model_name": "BCM4912",
        "display_name": "Broadcom BCM4912",
        "architecture": "ARMv8",
        "core_count": 4,
        "thread_count": 4,
        "base_freq_ghz": 1.8,
        "boost_freq_ghz": 2.4,
        "process_nm": 16,
        "launch_date": date(2023, 6, 1),
        "single_core_score": 490,
        "multi_core_score": 1720,
        "score_source": "public benchmark aggregate",
        "score_date": date(2023, 6, 15),
        "intro_short": "经典高性能 Broadcom 平台",
        "intro_full": "BCM4912 remains common in performance-oriented routers with solid WiFi 6 support.",
        "is_active": True,
    },
    {
        "slug": "ipq5322",
        "vendor": "Qualcomm",
        "model_name": "IPQ5322",
        "display_name": "Qualcomm IPQ5322",
        "architecture": "ARMv8",
        "core_count": 4,
        "thread_count": 4,
        "base_freq_ghz": 1.8,
        "boost_freq_ghz": 2.2,
        "process_nm": 14,
        "launch_date": date(2024, 3, 1),
        "single_core_score": 470,
        "multi_core_score": 1600,
        "score_source": "public benchmark aggregate",
        "score_date": date(2024, 3, 15),
        "intro_short": "适合 Mesh 路由器的 Qualcomm SoC",
        "intro_full": "Qualcomm IPQ5322 is a common platform for mesh-oriented WiFi 7 routers.",
        "is_active": True,
    },
    {
        "slug": "ipq9574",
        "vendor": "Qualcomm",
        "model_name": "IPQ9574",
        "display_name": "Qualcomm IPQ9574",
        "architecture": "ARMv8",
        "core_count": 4,
        "thread_count": 4,
        "base_freq_ghz": 2.2,
        "boost_freq_ghz": 2.8,
        "process_nm": 14,
        "launch_date": date(2024, 2, 1),
        "single_core_score": 560,
        "multi_core_score": 1900,
        "score_source": "public benchmark aggregate",
        "score_date": date(2024, 2, 15),
        "intro_short": "高端无线平台 Qualcomm SoC",
        "intro_full": "Qualcomm IPQ9574 is used in premium routers that need stronger CPU performance.",
        "is_active": True,
    },
]


ROUTERS = [
    {
        "slug": "asus-rt-be88u",
        "brand_slug": "asus",
        "cpu_slug": "bcm4916",
        "model_name": "RT-BE88U",
        "display_name": "ASUS RT-BE88U",
        "normalized_model": "RTBE88U",
        "series_name": "RT",
        "product_type": "router",
        "positioning": "flagship",
        "market_status": "active",
        "release_date": date(2024, 1, 1),
        "eol_date": None,
        "cover_image_url": "https://example.com/router/asus-rt-be88u.jpg",
        "gallery_json": [
            "https://example.com/router/asus-rt-be88u-1.jpg",
            "https://example.com/router/asus-rt-be88u-2.jpg",
        ],
        "hero_summary": "高端三频旗舰",
        "is_recommended": True,
        "is_featured": True,
        "is_active": True,
        "sort_order": 10,
        "specs": {
            "wifi_generation": "WiFi 7",
            "wireless_be": True,
            "band_count": 3,
            "supports_24ghz": True,
            "supports_5ghz": True,
            "supports_6ghz": True,
            "supports_mlo": True,
            "supports_320mhz": True,
            "rate_24_mbps": 1148,
            "rate_5_mbps": 5760,
            "rate_6_mbps": 5760,
            "cpu_model_text": "Broadcom BCM4916",
            "cpu_cores": 4,
            "cpu_threads": 4,
            "cpu_freq_ghz": 2.0,
            "ram_mb": 1024,
            "flash_mb": 256,
            "storage_mb": 0,
            "wan_ports": 1,
            "lan_ports": 4,
            "wan_lan_combo_ports": 0,
            "port_1g_count": 4,
            "port_2_5g_count": 0,
            "port_5g_count": 0,
            "port_10g_count": 1,
            "usb_ports": 2,
            "usb_2_count": 1,
            "usb_3_count": 1,
            "antenna_count": 8,
            "antenna_type": "external",
            "max_theoretical_devices": 128,
            "recommended_area_m2_min": 80,
            "recommended_area_m2_max": 160,
            "mesh_support": True,
            "ipv6_support": True,
            "link_aggregation_support": True,
            "dual_wan_support": True,
            "vpn_support": True,
            "adblock_support": True,
            "parental_control_support": True,
            "app_control_support": True,
            "flashable_status": "community",
        },
        "prices": [
            {
                "price_type": "new",
                "merchant": "jd",
                "channel": "listing",
                "product_url": "https://item.jd.com/rt-be88u.html",
                "affiliate_url": "https://union.jd.com/rt-be88u",
                "price_cny": 1999,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
            {
                "price_type": "used",
                "merchant": "jd",
                "channel": "second_hand",
                "product_url": "https://item.jd.com/rt-be88u-used.html",
                "affiliate_url": "https://union.jd.com/rt-be88u-used",
                "price_cny": 1350,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
        ],
        "highlights": [
            {"key": "wifi7", "label": "WiFi 7", "sort_order": 1},
            {"key": "port_2_5g", "label": "2.5G 网口", "sort_order": 2},
            {"key": "port_10g", "label": "10G 网口", "sort_order": 3},
            {"key": "usb3", "label": "USB 3.0", "sort_order": 4},
        ],
    },
    {
        "slug": "asus-gt-ax6000",
        "brand_slug": "asus",
        "cpu_slug": "bcm4912",
        "model_name": "GT-AX6000",
        "display_name": "ASUS GT-AX6000",
        "normalized_model": "GTAX6000",
        "series_name": "ROG",
        "product_type": "router",
        "positioning": "performance",
        "market_status": "active",
        "release_date": date(2023, 6, 1),
        "eol_date": None,
        "cover_image_url": "https://example.com/router/asus-gt-ax6000.jpg",
        "gallery_json": ["https://example.com/router/asus-gt-ax6000-1.jpg"],
        "hero_summary": "经典高性价比性能旗舰",
        "is_recommended": True,
        "is_featured": False,
        "is_active": True,
        "sort_order": 20,
        "specs": {
            "wifi_generation": "WiFi 6",
            "wireless_be": False,
            "band_count": 3,
            "supports_24ghz": True,
            "supports_5ghz": True,
            "supports_6ghz": False,
            "supports_mlo": False,
            "supports_320mhz": False,
            "rate_24_mbps": 1148,
            "rate_5_mbps": 4804,
            "rate_6_mbps": 0,
            "cpu_model_text": "Broadcom BCM4912",
            "cpu_cores": 4,
            "cpu_threads": 4,
            "cpu_freq_ghz": 1.8,
            "ram_mb": 1024,
            "flash_mb": 256,
            "storage_mb": 0,
            "wan_ports": 1,
            "lan_ports": 4,
            "wan_lan_combo_ports": 0,
            "port_1g_count": 2,
            "port_2_5g_count": 2,
            "port_5g_count": 0,
            "port_10g_count": 0,
            "usb_ports": 2,
            "usb_2_count": 1,
            "usb_3_count": 1,
            "antenna_count": 8,
            "antenna_type": "external",
            "max_theoretical_devices": 96,
            "recommended_area_m2_min": 70,
            "recommended_area_m2_max": 150,
            "mesh_support": True,
            "ipv6_support": True,
            "link_aggregation_support": True,
            "dual_wan_support": True,
            "vpn_support": True,
            "adblock_support": True,
            "parental_control_support": True,
            "app_control_support": True,
            "flashable_status": "community",
        },
        "prices": [
            {
                "price_type": "new",
                "merchant": "jd",
                "channel": "listing",
                "product_url": "https://item.jd.com/gt-ax6000.html",
                "affiliate_url": "https://union.jd.com/gt-ax6000",
                "price_cny": 1299,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
            {
                "price_type": "used",
                "merchant": "jd",
                "channel": "second_hand",
                "product_url": "https://item.jd.com/gt-ax6000-used.html",
                "affiliate_url": "https://union.jd.com/gt-ax6000-used",
                "price_cny": 899,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
        ],
        "highlights": [
            {"key": "wifi6", "label": "WiFi 6", "sort_order": 1},
            {"key": "port_2_5g", "label": "2.5G 网口", "sort_order": 2},
            {"key": "mesh", "label": "Mesh", "sort_order": 3},
            {"key": "usb3", "label": "USB 3.0", "sort_order": 4},
        ],
    },
    {
        "slug": "tp-link-deco-be65",
        "brand_slug": "tp-link",
        "cpu_slug": "ipq5322",
        "model_name": "Deco BE65",
        "display_name": "TP-Link Deco BE65",
        "normalized_model": "DecoBE65",
        "series_name": "Deco",
        "product_type": "router",
        "positioning": "mesh",
        "market_status": "active",
        "release_date": date(2024, 3, 1),
        "eol_date": None,
        "cover_image_url": "https://example.com/router/deco-be65.jpg",
        "gallery_json": ["https://example.com/router/deco-be65-1.jpg"],
        "hero_summary": "适合大户型 Mesh 覆盖",
        "is_recommended": False,
        "is_featured": True,
        "is_active": True,
        "sort_order": 30,
        "specs": {
            "wifi_generation": "WiFi 7",
            "wireless_be": True,
            "band_count": 3,
            "supports_24ghz": True,
            "supports_5ghz": True,
            "supports_6ghz": True,
            "supports_mlo": True,
            "supports_320mhz": True,
            "rate_24_mbps": 1148,
            "rate_5_mbps": 5760,
            "rate_6_mbps": 5760,
            "cpu_model_text": "Qualcomm IPQ5322",
            "cpu_cores": 4,
            "cpu_threads": 4,
            "cpu_freq_ghz": 1.8,
            "ram_mb": 512,
            "flash_mb": 128,
            "storage_mb": 0,
            "wan_ports": 1,
            "lan_ports": 2,
            "wan_lan_combo_ports": 0,
            "port_1g_count": 0,
            "port_2_5g_count": 2,
            "port_5g_count": 0,
            "port_10g_count": 0,
            "usb_ports": 0,
            "usb_2_count": 0,
            "usb_3_count": 0,
            "antenna_count": 6,
            "antenna_type": "internal",
            "max_theoretical_devices": 64,
            "recommended_area_m2_min": 90,
            "recommended_area_m2_max": 180,
            "mesh_support": True,
            "ipv6_support": True,
            "link_aggregation_support": False,
            "dual_wan_support": False,
            "vpn_support": False,
            "adblock_support": True,
            "parental_control_support": True,
            "app_control_support": True,
            "flashable_status": "official",
        },
        "prices": [
            {
                "price_type": "new",
                "merchant": "jd",
                "channel": "listing",
                "product_url": "https://item.jd.com/deco-be65.html",
                "affiliate_url": "https://union.jd.com/deco-be65",
                "price_cny": 1499,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
            {
                "price_type": "used",
                "merchant": "jd",
                "channel": "second_hand",
                "product_url": "https://item.jd.com/deco-be65-used.html",
                "affiliate_url": "https://union.jd.com/deco-be65-used",
                "price_cny": 1099,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
        ],
        "highlights": [
            {"key": "wifi7", "label": "WiFi 7", "sort_order": 1},
            {"key": "mesh", "label": "Mesh", "sort_order": 2},
            {"key": "port_2_5g", "label": "2.5G 网口", "sort_order": 3},
            {"key": "large_home", "label": "大户型覆盖", "sort_order": 4},
        ],
    },
    {
        "slug": "netgear-rs700s",
        "brand_slug": "netgear",
        "cpu_slug": "ipq9574",
        "model_name": "RS700S",
        "display_name": "NETGEAR RS700S",
        "normalized_model": "RS700S",
        "series_name": "Nighthawk",
        "product_type": "router",
        "positioning": "premium",
        "market_status": "active",
        "release_date": date(2024, 2, 1),
        "eol_date": None,
        "cover_image_url": "https://example.com/router/rs700s.jpg",
        "gallery_json": ["https://example.com/router/rs700s-1.jpg"],
        "hero_summary": "顶级性能，价格偏高",
        "is_recommended": False,
        "is_featured": True,
        "is_active": True,
        "sort_order": 40,
        "specs": {
            "wifi_generation": "WiFi 7",
            "wireless_be": True,
            "band_count": 3,
            "supports_24ghz": True,
            "supports_5ghz": True,
            "supports_6ghz": True,
            "supports_mlo": True,
            "supports_320mhz": True,
            "rate_24_mbps": 1148,
            "rate_5_mbps": 5760,
            "rate_6_mbps": 5760,
            "cpu_model_text": "Qualcomm IPQ9574",
            "cpu_cores": 4,
            "cpu_threads": 4,
            "cpu_freq_ghz": 2.2,
            "ram_mb": 1024,
            "flash_mb": 512,
            "storage_mb": 0,
            "wan_ports": 1,
            "lan_ports": 3,
            "wan_lan_combo_ports": 0,
            "port_1g_count": 1,
            "port_2_5g_count": 2,
            "port_5g_count": 0,
            "port_10g_count": 1,
            "usb_ports": 2,
            "usb_2_count": 0,
            "usb_3_count": 2,
            "antenna_count": 8,
            "antenna_type": "external",
            "max_theoretical_devices": 160,
            "recommended_area_m2_min": 100,
            "recommended_area_m2_max": 220,
            "mesh_support": True,
            "ipv6_support": True,
            "link_aggregation_support": True,
            "dual_wan_support": True,
            "vpn_support": True,
            "adblock_support": True,
            "parental_control_support": True,
            "app_control_support": True,
            "flashable_status": "experimental",
        },
        "prices": [
            {
                "price_type": "new",
                "merchant": "jd",
                "channel": "listing",
                "product_url": "https://item.jd.com/rs700s.html",
                "affiliate_url": "https://union.jd.com/rs700s",
                "price_cny": 2499,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
            {
                "price_type": "used",
                "merchant": "jd",
                "channel": "second_hand",
                "product_url": "https://item.jd.com/rs700s-used.html",
                "affiliate_url": "https://union.jd.com/rs700s-used",
                "price_cny": 1899,
                "captured_at": datetime(2026, 3, 25, 12, 0, tzinfo=UTC),
                "is_current": True,
            },
        ],
        "highlights": [
            {"key": "wifi7", "label": "WiFi 7", "sort_order": 1},
            {"key": "port_10g", "label": "10G 网口", "sort_order": 2},
            {"key": "port_2_5g", "label": "2.5G 网口", "sort_order": 3},
            {"key": "high_end", "label": "旗舰性能", "sort_order": 4},
        ],
    },
]


def _upsert_brand(payload: dict) -> Brand:
    brand = Brand.query.filter_by(slug=payload["slug"]).one_or_none()
    if brand is None:
        brand = Brand()
        db.session.add(brand)
    for key, value in payload.items():
        setattr(brand, key, value)
    return brand


def _upsert_cpu(payload: dict) -> Cpu:
    cpu = Cpu.query.filter_by(slug=payload["slug"]).one_or_none()
    if cpu is None:
        cpu = Cpu()
        db.session.add(cpu)
    for key, value in payload.items():
        setattr(cpu, key, value)
    return cpu


def _upsert_router(payload: dict, brand: Brand, cpu: Cpu) -> Router:
    router = Router.query.filter_by(slug=payload["slug"]).one_or_none()
    router_fields = {
        key: value
        for key, value in payload.items()
        if key not in {"brand_slug", "cpu_slug", "specs", "prices", "highlights"}
    }
    if router is None:
        router = Router(brand=brand, cpu=cpu)
        db.session.add(router)
    else:
        router.brand = brand
        router.cpu = cpu
    for key, value in router_fields.items():
        setattr(router, key, value)
    return router


def _upsert_router_spec(router: Router, payload: dict) -> RouterSpec:
    spec = RouterSpec.query.filter_by(router_id=router.id).one_or_none()
    if spec is None:
        spec = RouterSpec(router=router)
        db.session.add(spec)
    for key, value in payload.items():
        setattr(spec, key, value)
    return spec


def _upsert_router_price(router: Router, payload: dict) -> RouterPrice:
    price = RouterPrice.query.filter_by(
        router_id=router.id,
        price_type=payload["price_type"],
        merchant=payload["merchant"],
        channel=payload["channel"],
    ).one_or_none()
    if price is None:
        price = RouterPrice(router=router)
        db.session.add(price)
    for key, value in payload.items():
        setattr(price, key, value)
    return price


def _upsert_router_highlight(router: Router, payload: dict) -> RouterHighlight:
    highlight = RouterHighlight.query.filter_by(router_id=router.id, key=payload["key"]).one_or_none()
    if highlight is None:
        highlight = RouterHighlight(router=router)
        db.session.add(highlight)
    for key, value in payload.items():
        setattr(highlight, key, value)
    return highlight


def seed_demo_data(reset: bool = False) -> dict:
    if reset:
        db.drop_all()
        db.create_all()

    brands_by_slug = {payload["slug"]: _upsert_brand(payload) for payload in BRANDS}
    cpus_by_slug = {payload["slug"]: _upsert_cpu(payload) for payload in CPUS}
    db.session.flush()

    for payload in ROUTERS:
        brand = brands_by_slug[payload["brand_slug"]]
        cpu = cpus_by_slug[payload["cpu_slug"]]
        router = _upsert_router(payload, brand, cpu)
        db.session.flush()
        _upsert_router_spec(router, payload["specs"])
        for price_payload in payload["prices"]:
            _upsert_router_price(router, price_payload)
        for highlight_payload in payload["highlights"]:
            _upsert_router_highlight(router, highlight_payload)

    db.session.commit()

    return {
        "brands": Brand.query.count(),
        "cpus": Cpu.query.count(),
        "routers": Router.query.count(),
        "router_prices": RouterPrice.query.count(),
        "router_highlights": RouterHighlight.query.count(),
    }
