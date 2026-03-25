from __future__ import annotations

from sqlalchemy.orm import joinedload

from app.models import Brand, RouterModel


def serialize_router_list_item(router: RouterModel) -> dict:
    return {
        "id": router.id,
        "slug": router.slug,
        "model_name": router.model_name,
        "display_name": router.display_name,
        "normalized_model": router.normalized_model,
        "brand": {
            "slug": router.brand.slug,
            "name_cn": router.brand.name_cn,
            "display_name": router.brand.display_name,
        },
        "series": (
            {
                "slug": router.series.slug,
                "name": router.series.name,
                "display_name": router.series.display_name,
            }
            if router.series
            else None
        ),
        "cpu": (
            {
                "slug": router.cpu_chip.slug,
                "vendor": router.cpu_chip.vendor,
                "model_name": router.cpu_chip.model_name,
                "display_name": router.cpu_chip.display_name,
            }
            if router.cpu_chip
            else None
        ),
        "market_status": router.market_status,
        "wifi_generation_main": router.wifi_generation_main,
        "band_count": router.band_count,
        "price_cny": router.price_cny,
        "mesh_support": router.mesh_support,
        "usb_support": router.usb_support,
        "flashable_status_cached": router.flashable_status_cached,
        "cpu_score": float(router.cpu_score_cached) if router.cpu_score_cached is not None else None,
        "signal_score": float(router.signal_score) if router.signal_score is not None else None,
        "overall_score": float(router.overall_score) if router.overall_score is not None else None,
        "release_year": router.release_year,
        "cover_image_url": router.cover_image_url,
        "hero_summary": router.hero_summary,
        "is_recommended": router.is_recommended,
        "is_featured": router.is_featured,
    }


def serialize_router_detail(router: RouterModel) -> dict:
    return {
        "id": router.id,
        "slug": router.slug,
        "display_name": router.display_name,
        "brand": {
            "slug": router.brand.slug,
            "name_cn": router.brand.name_cn,
            "name_en": router.brand.name_en,
            "display_name": router.brand.display_name,
            "official_site": router.brand.official_site,
            "logo_url": router.brand.logo_url,
        },
        "series": (
            {
                "slug": router.series.slug,
                "name": router.series.name,
                "display_name": router.series.display_name,
            }
            if router.series
            else None
        ),
        "cpu": (
            {
                "slug": router.cpu_chip.slug,
                "vendor": router.cpu_chip.vendor,
                "model_name": router.cpu_chip.model_name,
                "display_name": router.cpu_chip.display_name,
            }
            if router.cpu_chip
            else None
        ),
        "router": {
            "model_name": router.model_name,
            "normalized_model": router.normalized_model,
            "wifi_generation_main": router.wifi_generation_main,
            "band_count": router.band_count,
            "price_cny": router.price_cny,
            "market_status": router.market_status,
            "release_year": router.release_year,
            "mesh_support": router.mesh_support,
            "usb_support": router.usb_support,
            "flashable_status_cached": router.flashable_status_cached,
            "is_recommended": router.is_recommended,
            "is_featured": router.is_featured,
        },
        "specs": (
            {
                "cpu_model_text": router.specs.cpu_model_text,
                "ram_mb": router.specs.ram_mb,
                "flash_mb": router.specs.flash_mb,
                "wan_ports": router.specs.wan_ports,
                "lan_ports": router.specs.lan_ports,
                "port_10g_count": router.specs.port_10g_count,
                "usb_ports": router.specs.usb_ports,
            }
            if router.specs
            else None
        ),
        "scores": (
            {
                "cpu_score": float(router.scores.cpu_score) if router.scores.cpu_score is not None else None,
                "signal_score": float(router.scores.signal_score) if router.scores.signal_score is not None else None,
                "overall_score": float(router.scores.overall_score) if router.scores.overall_score is not None else None,
                "value_score": float(router.scores.value_score) if router.scores.value_score is not None else None,
            }
            if router.scores
            else None
        ),
        "editorial": (
            {
                "short_recommendation": router.editorial.short_recommendation,
                "recommendation_text": router.editorial.recommendation_text,
                "pros": router.editorial.pros_json or [],
                "cons": router.editorial.cons_json or [],
                "fit_for": router.editorial.fit_for_json or [],
                "not_fit_for": router.editorial.not_fit_for_json or [],
                "risk_notes": router.editorial.risk_notes_json or [],
            }
            if router.editorial
            else None
        ),
        "firmware_supports": [
            {
                "firmware_type": item.firmware_type,
                "support_status": item.support_status,
                "support_url": item.support_url,
                "guide_url": item.guide_url,
                "download_url": item.download_url,
            }
            for item in router.firmware_supports.all()
        ],
        "commerce_links": [
            {
                "merchant": item.merchant,
                "link_type": item.link_type,
                "url": item.url,
                "affiliate_url": item.affiliate_url,
                "last_seen_price_cny": item.last_seen_price_cny,
            }
            for item in router.commerce_links.all()
        ],
        "sources": [
            {
                "role": item.link_role,
                "url": item.source_page.page_url,
                "title": item.source_page.title,
                "trust_score": float(item.trust_score) if item.trust_score is not None else None,
            }
            for item in router.source_links.all()
        ],
    }


def list_routers(page: int, per_page: int, brand_slug: str | None = None):
    query = RouterModel.query.options(
        joinedload(RouterModel.brand),
        joinedload(RouterModel.series),
        joinedload(RouterModel.cpu_chip),
    )

    if brand_slug:
        query = query.join(RouterModel.brand).filter(Brand.slug == brand_slug)

    return query.order_by(RouterModel.overall_score.desc().nullslast(), RouterModel.id.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )


def get_router_by_slug(slug: str) -> RouterModel | None:
    return RouterModel.query.options(
        joinedload(RouterModel.brand),
        joinedload(RouterModel.series),
        joinedload(RouterModel.cpu_chip),
        joinedload(RouterModel.specs),
        joinedload(RouterModel.scores),
        joinedload(RouterModel.editorial),
    ).filter_by(slug=slug).first()
