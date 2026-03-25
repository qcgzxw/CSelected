from __future__ import annotations

from sqlalchemy import func

from app.extensions import db
from app.models import Brand, Router, RouterHighlight, RouterPrice, RouterSpec


_PRICE_RANGES = [
    {"value": "0-999", "label": "0-999", "min": 0, "max": 999},
    {"value": "1000-1999", "label": "1000-1999", "min": 1000, "max": 1999},
    {"value": "2000-2999", "label": "2000-2999", "min": 2000, "max": 2999},
    {"value": "3000+", "label": "3000+", "min": 3000, "max": None},
]


def _count_current_new_prices_in_range(price_range: dict) -> int:
    query = RouterPrice.query.filter(
        RouterPrice.price_type == "new",
        RouterPrice.is_current.is_(True),
    )
    if price_range["min"] is not None:
        query = query.filter(RouterPrice.price_cny >= price_range["min"])
    if price_range["max"] is not None:
        query = query.filter(RouterPrice.price_cny <= price_range["max"])
    return query.count()


def _price_ranges() -> list[dict]:
    return [
        {
            **price_range,
            "count": _count_current_new_prices_in_range(price_range),
        }
        for price_range in _PRICE_RANGES
    ]


def _brands() -> list[dict]:
    rows = (
        db.session.query(
            Brand.slug,
            Brand.name_cn,
            func.count(Router.id).label("count"),
        )
        .outerjoin(Router, Router.brand_id == Brand.id)
        .group_by(Brand.id)
        .order_by(Brand.sort_order.asc(), Brand.id.asc())
        .all()
    )
    return [
        {"slug": row.slug, "name_cn": row.name_cn, "count": row.count}
        for row in rows
    ]


def _wifi_generations() -> list[dict]:
    rows = (
        db.session.query(
            RouterSpec.wifi_generation,
            func.count(RouterSpec.id).label("count"),
        )
        .filter(RouterSpec.wifi_generation.isnot(None))
        .group_by(RouterSpec.wifi_generation)
        .order_by(RouterSpec.wifi_generation.asc())
        .all()
    )
    return [{"value": row.wifi_generation, "count": row.count} for row in rows]


def _interfaces() -> list[dict]:
    return [
        {
            "key": "port_2_5g_count",
            "label": "2.5G 网口",
            "count": RouterSpec.query.filter(RouterSpec.port_2_5g_count > 0).count(),
        },
        {
            "key": "port_5g_count",
            "label": "5G 网口",
            "count": RouterSpec.query.filter(RouterSpec.port_5g_count > 0).count(),
        },
        {
            "key": "port_10g_count",
            "label": "10G 网口",
            "count": RouterSpec.query.filter(RouterSpec.port_10g_count > 0).count(),
        },
        {
            "key": "usb_ports",
            "label": "USB 接口",
            "count": RouterSpec.query.filter(RouterSpec.usb_ports > 0).count(),
        },
        {
            "key": "mesh_support",
            "label": "Mesh",
            "count": RouterSpec.query.filter(RouterSpec.mesh_support.is_(True)).count(),
        },
        {
            "key": "flashable_status",
            "label": "刷机支持",
            "count": RouterSpec.query.filter(RouterSpec.flashable_status.isnot(None)).count(),
        },
    ]


def _highlights() -> list[dict]:
    rows = (
        db.session.query(
            RouterHighlight.key,
            RouterHighlight.label,
            func.min(RouterHighlight.sort_order).label("sort_order"),
            func.count(RouterHighlight.id).label("count"),
        )
        .group_by(RouterHighlight.key, RouterHighlight.label)
        .order_by(func.min(RouterHighlight.sort_order).asc(), RouterHighlight.key.asc())
        .all()
    )
    return [{"key": row.key, "label": row.label, "count": row.count} for row in rows]


def get_router_filter_metadata() -> dict:
    return {
        "brands": _brands(),
        "price_ranges": _price_ranges(),
        "interfaces": _interfaces(),
        "highlights": _highlights(),
        "wifi_generations": _wifi_generations(),
    }
