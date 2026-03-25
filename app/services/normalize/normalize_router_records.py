from __future__ import annotations

from app.extensions import db
from app.models import Brand, CpuAlias, CpuChip, RawRouterRecord, RouterModel, RouterSourceLink, RouterSpec


def _slugify(value: str) -> str:
    return value.strip().lower().replace(" ", "-")


def _normalize_brand(raw_brand: str | None, source_site_key: str | None) -> tuple[str, str]:
    if raw_brand:
        display_name = raw_brand.strip()
    elif source_site_key:
        display_name = source_site_key.split("-")[0]
    else:
        display_name = "unknown"
    return _slugify(display_name), display_name.upper() if display_name.isascii() else display_name


def _normalize_cpu(cpu_text: str | None) -> tuple[str | None, str | None, str | None]:
    if not cpu_text:
        return None, None, None
    parts = cpu_text.strip().split()
    if len(parts) == 1:
        return None, parts[0], parts[0]
    vendor = parts[0]
    model_name = " ".join(parts[1:])
    slug = _slugify(model_name)
    return vendor, model_name, slug


def normalize_raw_router_record(raw_record_id: int) -> dict:
    raw_record = db.session.get(RawRouterRecord, raw_record_id)
    if raw_record is None:
        raise ValueError(f"raw router record {raw_record_id} not found")
    raw_data = raw_record.raw_data_json or {}

    brand_slug, brand_display_name = _normalize_brand(
        raw_brand=raw_record.brand_text,
        source_site_key=raw_record.source_site.site_key if raw_record.source_site else None,
    )
    brand = Brand.query.filter_by(slug=brand_slug).first()
    if brand is None:
        brand = Brand(slug=brand_slug, name_cn=brand_display_name, display_name=brand_display_name)
        db.session.add(brand)
        db.session.flush()

    cpu_chip = None
    vendor, model_name, cpu_slug = _normalize_cpu(raw_record.cpu_text)
    if model_name and cpu_slug:
        cpu_chip = CpuChip.query.filter_by(slug=cpu_slug).first()
        if cpu_chip is None:
            cpu_chip = CpuChip(
                slug=cpu_slug,
                vendor=vendor or "Unknown",
                model_name=model_name,
                display_name=raw_record.cpu_text,
            )
            db.session.add(cpu_chip)
            db.session.flush()
        alias = CpuAlias.query.filter_by(cpu_chip_id=cpu_chip.id, alias_name=raw_record.cpu_text).first()
        if alias is None:
            db.session.add(CpuAlias(cpu_chip_id=cpu_chip.id, alias_name=raw_record.cpu_text, alias_type="raw", is_primary=True))

    normalized_model = (raw_record.model_text or raw_record.title_text or "unknown").upper().replace(" ", "").replace("-", "")
    router_slug = f"{brand.slug}-{_slugify(raw_record.model_text or raw_record.title_text or 'unknown')}"
    router = RouterModel.query.filter_by(brand_id=brand.id, normalized_model=normalized_model).first()
    if router is None:
        router = RouterModel(
            brand_id=brand.id,
            cpu_chip_id=cpu_chip.id if cpu_chip else None,
            slug=router_slug,
            model_name=raw_record.model_text or raw_record.title_text or "Unknown",
            display_name=f"{brand.display_name} {raw_record.model_text or raw_record.title_text or 'Unknown'}",
            normalized_model=normalized_model,
            product_type="router",
            wifi_generation_main=raw_data.get("wifi_generation_main"),
            price_cny=int(raw_record.price_text) if raw_record.price_text and raw_record.price_text.isdigit() else None,
        )
        db.session.add(router)
        db.session.flush()
    elif cpu_chip and router.cpu_chip_id is None:
        router.cpu_chip_id = cpu_chip.id

    spec = RouterSpec.query.filter_by(router_model_id=router.id).first()
    if spec is None:
        spec = RouterSpec(router_model_id=router.id)
        db.session.add(spec)

    spec.ram_mb = raw_data.get("ram_mb")
    spec.flash_mb = raw_data.get("flash_mb")
    spec.raw_spec_json = raw_data

    source_link = RouterSourceLink.query.filter_by(
        router_model_id=router.id,
        source_page_id=raw_record.source_page_id,
        link_role="official",
    ).first()
    if source_link is None:
        db.session.add(
            RouterSourceLink(
                router_model_id=router.id,
                source_page_id=raw_record.source_page_id,
                link_role="official",
                is_primary=True,
            )
        )

    raw_record.parse_status = "normalized"
    db.session.commit()

    return {
        "brand_id": brand.id,
        "cpu_chip_id": cpu_chip.id if cpu_chip else None,
        "router_model_id": router.id,
    }
