from __future__ import annotations

from collections import defaultdict

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice, RouterSpec


def _serialize_brand(brand: Brand) -> dict:
    return {
        "slug": brand.slug,
        "name_cn": brand.name_cn,
        "name_en": brand.name_en,
        "display_name": brand.display_name,
        "logo_url": brand.logo_url,
    }


def _serialize_cpu_identity(cpu: Cpu | None) -> dict | None:
    if cpu is None:
        return None
    return {
        "slug": cpu.slug,
        "vendor": cpu.vendor,
        "model_name": cpu.model_name,
        "display_name": cpu.display_name,
        "single_core_score": float(cpu.single_core_score) if cpu.single_core_score is not None else None,
        "multi_core_score": float(cpu.multi_core_score) if cpu.multi_core_score is not None else None,
    }


def _serialize_cpu_detail(cpu: Cpu | None) -> dict | None:
    if cpu is None:
        return None
    return {
        "slug": cpu.slug,
        "vendor": cpu.vendor,
        "model_name": cpu.model_name,
        "display_name": cpu.display_name,
        "architecture": cpu.architecture,
        "core_count": cpu.core_count,
        "thread_count": cpu.thread_count,
        "base_freq_ghz": float(cpu.base_freq_ghz) if cpu.base_freq_ghz is not None else None,
        "boost_freq_ghz": float(cpu.boost_freq_ghz) if cpu.boost_freq_ghz is not None else None,
        "process_nm": cpu.process_nm,
        "launch_date": cpu.launch_date.isoformat() if cpu.launch_date else None,
        "single_core_score": float(cpu.single_core_score) if cpu.single_core_score is not None else None,
        "multi_core_score": float(cpu.multi_core_score) if cpu.multi_core_score is not None else None,
        "score_source": cpu.score_source,
        "score_date": cpu.score_date.isoformat() if cpu.score_date else None,
        "intro_short": cpu.intro_short,
        "intro_full": cpu.intro_full,
    }


def _serialize_price(price: RouterPrice | None) -> dict | None:
    if price is None:
        return None
    return {
        "merchant": price.merchant,
        "channel": price.channel,
        "product_url": price.product_url,
        "affiliate_url": price.affiliate_url,
        "price_cny": price.price_cny,
        "captured_at": price.captured_at.isoformat() if price.captured_at else None,
        "is_current": price.is_current,
    }


def _serialize_spec_summary(spec: RouterSpec | None) -> dict:
    if spec is None:
        return {}
    return {
        "wifi_generation": spec.wifi_generation,
        "band_count": spec.band_count,
        "cpu_cores": spec.cpu_cores,
        "cpu_freq_ghz": float(spec.cpu_freq_ghz) if spec.cpu_freq_ghz is not None else None,
        "ram_mb": spec.ram_mb,
        "port_2_5g_count": spec.port_2_5g_count,
        "port_10g_count": spec.port_10g_count,
        "usb_ports": spec.usb_ports,
        "mesh_support": spec.mesh_support,
        "flashable_status": spec.flashable_status,
    }


def _serialize_spec_detail(spec: RouterSpec | None) -> dict:
    if spec is None:
        return {}
    return {
        "wifi_generation": spec.wifi_generation,
        "wireless_be": spec.wireless_be,
        "band_count": spec.band_count,
        "supports_24ghz": spec.supports_24ghz,
        "supports_5ghz": spec.supports_5ghz,
        "supports_6ghz": spec.supports_6ghz,
        "supports_mlo": spec.supports_mlo,
        "supports_320mhz": spec.supports_320mhz,
        "rate_24_mbps": spec.rate_24_mbps,
        "rate_5_mbps": spec.rate_5_mbps,
        "rate_6_mbps": spec.rate_6_mbps,
        "cpu_model_text": spec.cpu_model_text,
        "cpu_cores": spec.cpu_cores,
        "cpu_threads": spec.cpu_threads,
        "cpu_freq_ghz": float(spec.cpu_freq_ghz) if spec.cpu_freq_ghz is not None else None,
        "ram_mb": spec.ram_mb,
        "flash_mb": spec.flash_mb,
        "storage_mb": spec.storage_mb,
        "wan_ports": spec.wan_ports,
        "lan_ports": spec.lan_ports,
        "wan_lan_combo_ports": spec.wan_lan_combo_ports,
        "port_1g_count": spec.port_1g_count,
        "port_2_5g_count": spec.port_2_5g_count,
        "port_5g_count": spec.port_5g_count,
        "port_10g_count": spec.port_10g_count,
        "usb_ports": spec.usb_ports,
        "usb_2_count": spec.usb_2_count,
        "usb_3_count": spec.usb_3_count,
        "antenna_count": spec.antenna_count,
        "antenna_type": spec.antenna_type,
        "max_theoretical_devices": spec.max_theoretical_devices,
        "recommended_area_m2_min": spec.recommended_area_m2_min,
        "recommended_area_m2_max": spec.recommended_area_m2_max,
        "mesh_support": spec.mesh_support,
        "ipv6_support": spec.ipv6_support,
        "link_aggregation_support": spec.link_aggregation_support,
        "dual_wan_support": spec.dual_wan_support,
        "vpn_support": spec.vpn_support,
        "adblock_support": spec.adblock_support,
        "parental_control_support": spec.parental_control_support,
        "app_control_support": spec.app_control_support,
        "flashable_status": spec.flashable_status,
    }


def _load_current_prices_by_router_id(router_ids: list[int]) -> dict[int, dict[str, RouterPrice]]:
    if not router_ids:
        return {}

    rows = (
        RouterPrice.query.filter(
            RouterPrice.router_id.in_(router_ids),
            RouterPrice.is_current.is_(True),
        )
        .order_by(RouterPrice.router_id.asc(), RouterPrice.price_type.asc(), RouterPrice.id.desc())
        .all()
    )
    result: dict[int, dict[str, RouterPrice]] = defaultdict(dict)
    for row in rows:
        result[row.router_id].setdefault(row.price_type, row)
    return result


def _load_highlights_by_router_id(router_ids: list[int]) -> dict[int, list[RouterHighlight]]:
    if not router_ids:
        return {}

    rows = (
        RouterHighlight.query.filter(RouterHighlight.router_id.in_(router_ids))
        .order_by(RouterHighlight.router_id.asc(), RouterHighlight.sort_order.asc(), RouterHighlight.id.asc())
        .all()
    )
    result: dict[int, list[RouterHighlight]] = defaultdict(list)
    for row in rows:
        result[row.router_id].append(row)
    return result


def _router_tags(highlights: list[RouterHighlight] | None) -> list[str]:
    if not highlights:
        return []
    return [highlight.label for highlight in highlights]


def _router_price_bundle(prices: dict[str, RouterPrice] | None) -> dict:
    prices = prices or {}
    return {
        "new": _serialize_price(prices.get("new")),
        "used": _serialize_price(prices.get("used")),
    }


def _price_value(prices: dict[str, RouterPrice] | None, price_type: str) -> int | None:
    serialized = _serialize_price((prices or {}).get(price_type))
    if serialized is None:
        return None
    return serialized["price_cny"]


def _router_identity(router: Router) -> dict:
    return {
        "id": router.id,
        "slug": router.slug,
        "display_name": router.display_name,
        "brand": _serialize_brand(router.brand),
        "cpu": _serialize_cpu_identity(router.cpu),
    }


def load_router_context(routers: list[Router]) -> tuple[dict[int, dict[str, RouterPrice]], dict[int, list[RouterHighlight]]]:
    router_ids = [router.id for router in routers]
    return _load_current_prices_by_router_id(router_ids), _load_highlights_by_router_id(router_ids)


def serialize_router_list_item(
    router: Router,
    price_map: dict[str, RouterPrice] | None = None,
    highlights: list[RouterHighlight] | None = None,
) -> dict:
    price_bundle = _router_price_bundle(price_map)
    tags = _router_tags(highlights)

    return {
        "id": router.id,
        "slug": router.slug,
        "model_name": router.model_name,
        "display_name": router.display_name,
        "normalized_model": router.normalized_model,
        "brand": _serialize_brand(router.brand),
        "cpu": _serialize_cpu_identity(router.cpu),
        "price": price_bundle,
        "tags": tags,
        "summary_specs": _serialize_spec_summary(router.specs),
        "market_status": router.market_status,
        "cover_image_url": router.cover_image_url,
        "hero_summary": router.hero_summary,
        "is_recommended": router.is_recommended,
        "is_featured": router.is_featured,
    }


def serialize_router_detail(
    router: Router,
    price_map: dict[str, RouterPrice] | None = None,
    highlights: list[RouterHighlight] | None = None,
) -> dict:
    price_bundle = _router_price_bundle(price_map)
    tags = _router_tags(highlights)
    primary_price = price_bundle.get("new") or price_bundle.get("used")

    return {
        "id": router.id,
        "slug": router.slug,
        "display_name": router.display_name,
        "brand": _serialize_brand(router.brand),
        "cpu": _serialize_cpu_detail(router.cpu),
        "hero": {
            "cover_image_url": router.cover_image_url,
            "gallery": router.gallery_json or [],
            "hero_summary": router.hero_summary,
            "new_price_cny": price_bundle.get("new", {}).get("price_cny") if price_bundle.get("new") else None,
            "used_price_cny": price_bundle.get("used", {}).get("price_cny") if price_bundle.get("used") else None,
            "buy_url": (primary_price or {}).get("product_url") if primary_price else None,
            "affiliate_url": (primary_price or {}).get("affiliate_url") if primary_price else None,
            "tags": tags,
        },
        "overview": {
            "model_name": router.model_name,
            "normalized_model": router.normalized_model,
            "series_name": router.series_name,
            "product_type": router.product_type,
            "positioning": router.positioning,
            "market_status": router.market_status,
            "release_date": router.release_date.isoformat() if router.release_date else None,
            "eol_date": router.eol_date.isoformat() if router.eol_date else None,
            "is_recommended": router.is_recommended,
            "is_featured": router.is_featured,
        },
        "specs": _serialize_spec_detail(router.specs),
        "compare_fields": _router_compare_fields(router, price_bundle),
        "price": price_bundle,
        "tags": tags,
    }


def _router_compare_fields(router: Router, price_bundle: dict) -> dict:
    spec = router.specs
    return {
        "new_price_cny": price_bundle.get("new", {}).get("price_cny") if price_bundle.get("new") else None,
        "used_price_cny": price_bundle.get("used", {}).get("price_cny") if price_bundle.get("used") else None,
        "wifi_generation": spec.wifi_generation if spec else None,
        "band_count": spec.band_count if spec else None,
        "cpu_model_text": spec.cpu_model_text if spec else None,
        "cpu_cores": spec.cpu_cores if spec else None,
        "cpu_freq_ghz": float(spec.cpu_freq_ghz) if spec and spec.cpu_freq_ghz is not None else None,
        "cpu_single_core_score": float(router.cpu.single_core_score) if router.cpu and router.cpu.single_core_score is not None else None,
        "cpu_multi_core_score": float(router.cpu.multi_core_score) if router.cpu and router.cpu.multi_core_score is not None else None,
        "ram_mb": spec.ram_mb if spec else None,
        "flash_mb": spec.flash_mb if spec else None,
        "port_1g_count": spec.port_1g_count if spec else None,
        "port_2_5g_count": spec.port_2_5g_count if spec else None,
        "port_5g_count": spec.port_5g_count if spec else None,
        "port_10g_count": spec.port_10g_count if spec else None,
        "usb_ports": spec.usb_ports if spec else None,
        "mesh_support": spec.mesh_support if spec else None,
        "flashable_status": spec.flashable_status if spec else None,
    }


def _comparison_groups(routers: list[Router], price_map: dict[int, dict[str, RouterPrice]]) -> list[dict]:
    def values_for(extractor):
        return [extractor(router) for router in routers]

    return [
        {
            "group": "价格",
            "items": [
                {
                    "field": "new_price_cny",
                    "label": "全新参考价",
                    "values": values_for(lambda router: _price_value(price_map.get(router.id), "new")),
                },
                {
                    "field": "used_price_cny",
                    "label": "二手参考价",
                    "values": values_for(lambda router: _price_value(price_map.get(router.id), "used")),
                },
            ],
        },
        {
            "group": "无线",
            "items": [
                {
                    "field": "wifi_generation",
                    "label": "WiFi 代际",
                    "values": values_for(lambda router: router.specs.wifi_generation if router.specs else None),
                },
                {
                    "field": "band_count",
                    "label": "频段数",
                    "values": values_for(lambda router: router.specs.band_count if router.specs else None),
                },
                {
                    "field": "supports_mlo",
                    "label": "MLO",
                    "values": values_for(lambda router: router.specs.supports_mlo if router.specs else None),
                },
                {
                    "field": "supports_320mhz",
                    "label": "320MHz",
                    "values": values_for(lambda router: router.specs.supports_320mhz if router.specs else None),
                },
            ],
        },
        {
            "group": "硬件",
            "items": [
                {
                    "field": "cpu_model_text",
                    "label": "处理器",
                    "values": values_for(lambda router: router.specs.cpu_model_text if router.specs else None),
                },
                {
                    "field": "cpu_cores",
                    "label": "CPU 核心数",
                    "values": values_for(lambda router: router.specs.cpu_cores if router.specs else None),
                },
                {
                    "field": "cpu_freq_ghz",
                    "label": "CPU 频率",
                    "values": values_for(
                        lambda router: float(router.specs.cpu_freq_ghz) if router.specs and router.specs.cpu_freq_ghz is not None else None
                    ),
                },
                {
                    "field": "ram_mb",
                    "label": "运行内存",
                    "values": values_for(lambda router: router.specs.ram_mb if router.specs else None),
                },
                {
                    "field": "flash_mb",
                    "label": "闪存",
                    "values": values_for(lambda router: router.specs.flash_mb if router.specs else None),
                },
            ],
        },
        {
            "group": "接口",
            "items": [
                {
                    "field": "port_1g_count",
                    "label": "1G 网口",
                    "values": values_for(lambda router: router.specs.port_1g_count if router.specs else None),
                },
                {
                    "field": "port_2_5g_count",
                    "label": "2.5G 网口",
                    "values": values_for(lambda router: router.specs.port_2_5g_count if router.specs else None),
                },
                {
                    "field": "port_5g_count",
                    "label": "5G 网口",
                    "values": values_for(lambda router: router.specs.port_5g_count if router.specs else None),
                },
                {
                    "field": "port_10g_count",
                    "label": "10G 网口",
                    "values": values_for(lambda router: router.specs.port_10g_count if router.specs else None),
                },
                {
                    "field": "usb_ports",
                    "label": "USB 接口",
                    "values": values_for(lambda router: router.specs.usb_ports if router.specs else None),
                },
            ],
        },
    ]


def serialize_router_compare_row(routers: list[Router]) -> dict:
    router_ids = [router.id for router in routers]
    price_map = _load_current_prices_by_router_id(router_ids)
    highlight_map = _load_highlights_by_router_id(router_ids)

    return {
        "routers": [
            {
                **_router_identity(router),
                "price": _router_price_bundle(price_map.get(router.id)),
                "tags": _router_tags(highlight_map.get(router.id)),
            }
            for router in routers
        ],
        "groups": _comparison_groups(routers, price_map),
    }


def _apply_router_filters(
    query,
    *,
    brand_slug: str | None = None,
    cpu_slug: str | None = None,
    wifi_generation: str | None = None,
    price_min: int | None = None,
    price_max: int | None = None,
    has_2_5g: str | None = None,
    has_10g: str | None = None,
    mesh: str | None = None,
    usb: str | None = None,
    flashable: str | None = None,
    highlights: str | None = None,
):
    if brand_slug:
        query = query.join(Router.brand).filter(Brand.slug == brand_slug)
    if cpu_slug:
        query = query.join(Router.cpu).filter(Cpu.slug == cpu_slug)

    if any(value is not None for value in [wifi_generation, has_2_5g, has_10g, mesh, usb, flashable, highlights]):
        query = query.join(Router.specs)

    if wifi_generation:
        query = query.filter(RouterSpec.wifi_generation == wifi_generation)

    def _parse_bool(value: bool | str | None) -> bool | None:
        if value is None:
            return None
        if isinstance(value, bool):
            return value
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
        return None

    bool_filters = {
        "has_2_5g": (has_2_5g, RouterSpec.port_2_5g_count > 0, RouterSpec.port_2_5g_count == 0),
        "has_10g": (has_10g, RouterSpec.port_10g_count > 0, RouterSpec.port_10g_count == 0),
        "mesh": (mesh, RouterSpec.mesh_support.is_(True), RouterSpec.mesh_support.is_(False)),
        "usb": (usb, RouterSpec.usb_ports > 0, RouterSpec.usb_ports == 0),
        "flashable": (flashable, RouterSpec.flashable_status.isnot(None), RouterSpec.flashable_status.is_(None)),
    }
    for _, (raw_value, true_clause, false_clause) in bool_filters.items():
        parsed = _parse_bool(raw_value)
        if parsed is True:
            query = query.filter(true_clause)
        elif parsed is False:
            query = query.filter(false_clause)

    if highlights:
        highlight_values = [value.strip() for value in highlights.split(",") if value.strip()]
        if highlight_values:
            query = query.join(Router.highlights).filter(
                or_(
                    func.lower(RouterHighlight.key).in_([value.lower() for value in highlight_values]),
                    func.lower(RouterHighlight.label).in_([value.lower() for value in highlight_values]),
                )
            )

    current_new_price = (
        db.session.query(
            RouterPrice.router_id.label("router_id"),
            RouterPrice.price_cny.label("price_cny"),
        )
        .filter(RouterPrice.price_type == "new", RouterPrice.is_current.is_(True))
        .subquery()
    )
    if price_min is not None or price_max is not None:
        query = query.outerjoin(current_new_price, current_new_price.c.router_id == Router.id)
    if price_min is not None:
        query = query.filter(current_new_price.c.price_cny >= price_min)
    if price_max is not None:
        query = query.filter(current_new_price.c.price_cny <= price_max)

    return query


def list_routers(
    page: int,
    per_page: int,
    brand_slug: str | None = None,
    cpu_slug: str | None = None,
    wifi_generation: str | None = None,
    price_min: int | None = None,
    price_max: int | None = None,
    has_2_5g: str | None = None,
    has_10g: str | None = None,
    mesh: str | None = None,
    usb: str | None = None,
    flashable: str | None = None,
    highlights: str | None = None,
):
    query = Router.query.options(
        joinedload(Router.brand),
        joinedload(Router.cpu),
        joinedload(Router.specs),
    )
    query = _apply_router_filters(
        query,
        brand_slug=brand_slug,
        cpu_slug=cpu_slug,
        wifi_generation=wifi_generation,
        price_min=price_min,
        price_max=price_max,
        has_2_5g=has_2_5g,
        has_10g=has_10g,
        mesh=mesh,
        usb=usb,
        flashable=flashable,
        highlights=highlights,
    )

    return query.order_by(Router.sort_order.asc(), Router.id.asc()).distinct().paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )


def get_routers_by_slugs(slugs: list[str]) -> list[Router]:
    if not slugs:
        return []

    rows = (
        Router.query.options(
            joinedload(Router.brand),
            joinedload(Router.cpu),
            joinedload(Router.specs),
        )
        .filter(Router.slug.in_(slugs))
        .all()
    )
    by_slug = {row.slug: row for row in rows}
    return [by_slug[slug] for slug in slugs if slug in by_slug]


def get_router_by_slug(slug: str) -> Router | None:
    return (
        Router.query.options(
            joinedload(Router.brand),
            joinedload(Router.cpu),
            joinedload(Router.specs),
        )
        .filter_by(slug=slug)
        .first()
    )
