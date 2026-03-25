from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

from app.extensions import db
from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice


class CatalogImportError(ValueError):
    pass


_BOOLEAN_TRUE_VALUES = {"1", "true", "yes", "y", "on"}
_BOOLEAN_FALSE_VALUES = {"0", "false", "no", "n", "off"}


@dataclass(frozen=True)
class _CatalogBundle:
    brands: list[dict[str, Any]]
    cpus: list[dict[str, Any]]
    routers: list[dict[str, Any]]
    router_prices: list[dict[str, Any]]
    router_highlights: list[dict[str, Any]]


def import_catalog(path: str | Path) -> dict[str, int]:
    bundle = _load_bundle(Path(path))

    try:
        for item in bundle.brands:
            _upsert_brand(_require_fields(item, "brand", ("slug", "name_cn", "display_name")))

        for item in bundle.cpus:
            _upsert_cpu(
                _require_fields(
                    item,
                    "cpu",
                    ("slug", "vendor", "model_name", "display_name", "single_core_score", "multi_core_score"),
                )
            )

        db.session.flush()

        for item in bundle.routers:
            _upsert_router(
                _require_fields(item, "router", ("slug", "brand_slug", "cpu_slug", "model_name", "display_name"))
            )

        db.session.flush()

        for item in bundle.router_prices:
            _upsert_router_price(
                _require_fields(item, "router_price", ("router_slug", "price_type", "merchant", "price_cny", "is_current"))
            )

        for item in bundle.router_highlights:
            _upsert_router_highlight(_require_fields(item, "router_highlight", ("router_slug", "key", "label")))

        db.session.commit()
    except CatalogImportError:
        db.session.rollback()
        raise
    except Exception as exc:  # pragma: no cover - defensive rollback path
        db.session.rollback()
        raise CatalogImportError(str(exc)) from exc

    return {
        "brands": Brand.query.count(),
        "cpus": Cpu.query.count(),
        "routers": Router.query.count(),
        "router_prices": RouterPrice.query.count(),
        "router_highlights": RouterHighlight.query.count(),
    }


def _load_bundle(path: Path) -> _CatalogBundle:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return _load_json_bundle(path)
    if suffix == ".csv":
        return _load_csv_bundle(path)
    raise CatalogImportError(f"unsupported catalog file type: {path.suffix or 'missing suffix'}")


def _determine_entity_type_from_filename(filename: str) -> str | None:
    """Determine entity type from filename."""
    filename_lower = filename.lower()
    if filename_lower in ("brands.csv", "brand.csv"):
        return "brands"
    if filename_lower in ("cpus.csv", "cpu.csv"):
        return "cpus"
    if filename_lower in ("routers.csv", "router.csv"):
        return "routers"
    if filename_lower in ("router_prices.csv", "router_price.csv"):
        return "router_prices"
    if filename_lower in ("router_highlights.csv", "router_highlight.csv"):
        return "router_highlights"
    return None


def _load_json_bundle(path: Path) -> _CatalogBundle:
    with path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)

    if not isinstance(raw, dict):
        raise CatalogImportError("catalog json must be an object with section arrays")

    return _CatalogBundle(
        brands=_ensure_section_list(raw, "brands"),
        cpus=_ensure_section_list(raw, "cpus"),
        routers=_ensure_section_list(raw, "routers"),
        router_prices=_ensure_section_list(raw, "router_prices"),
        router_highlights=_ensure_section_list(raw, "router_highlights"),
    )


def _load_csv_bundle(path: Path) -> _CatalogBundle:
    sections: dict[str, list[dict[str, Any]]] = {
        "brands": [],
        "cpus": [],
        "routers": [],
        "router_prices": [],
        "router_highlights": [],
    }
    kind_map = {
        "brand": "brands",
        "brands": "brands",
        "cpu": "cpus",
        "cpus": "cpus",
        "router": "routers",
        "routers": "routers",
        "router_price": "router_prices",
        "router_prices": "router_prices",
        "router_highlight": "router_highlights",
        "router_highlights": "router_highlights",
    }

    # Check if filename indicates entity type (single-entity file)
    file_entity_type = _determine_entity_type_from_filename(path.name)

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise CatalogImportError("catalog csv must include a header row")

        # If filename indicates entity type, use that (no kind column needed)
        if file_entity_type:
            for row in reader:
                cleaned = {key: value for key, value in row.items() if value not in {"", None}}
                sections[file_entity_type].append(cleaned)
        else:
            # Fall back to kind column for mixed-entity files
            if "kind" not in reader.fieldnames:
                raise CatalogImportError(
                    "catalog csv must include a kind column, "
                    "or use a filename that indicates the entity type "
                    "(brands.csv, cpus.csv, routers.csv, router_prices.csv, router_highlights.csv)"
                )
            for row in reader:
                kind = (row.get("kind") or "").strip().lower()
                if not kind:
                    continue
                section = kind_map.get(kind)
                if section is None:
                    raise CatalogImportError(f"unknown catalog row kind: {kind}")
                cleaned = {key: value for key, value in row.items() if key != "kind" and value not in {"", None}}
                sections[section].append(cleaned)

    return _CatalogBundle(**sections)


def _ensure_section_list(raw: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = raw.get(key, [])
    if value is None:
        return []
    if not isinstance(value, list):
        raise CatalogImportError(f"catalog section {key!r} must be an array")
    if not all(isinstance(item, dict) for item in value):
        raise CatalogImportError(f"catalog section {key!r} must contain objects")
    return value


def _require_fields(payload: dict[str, Any], entity_name: str, required_fields: tuple[str, ...]) -> dict[str, Any]:
    missing = [field for field in required_fields if field not in payload or payload[field] in {"", None}]
    if missing:
        raise CatalogImportError(f"missing required field(s) for {entity_name}: {', '.join(missing)}")
    return payload


def _parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in _BOOLEAN_TRUE_VALUES:
            return True
        if normalized in _BOOLEAN_FALSE_VALUES:
            return False
    raise CatalogImportError(f"invalid boolean value: {value!r}")


def _parse_int(value: Any) -> int:
    if isinstance(value, bool):
        raise CatalogImportError(f"invalid integer value: {value!r}")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise CatalogImportError(f"invalid integer value: {value!r}") from exc


def _parse_float(value: Any) -> float:
    if isinstance(value, bool):
        raise CatalogImportError(f"invalid numeric value: {value!r}")
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise CatalogImportError(f"invalid numeric value: {value!r}") from exc


def _parse_date(value: Any) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise CatalogImportError(f"invalid date value: {value!r}") from exc
    raise CatalogImportError(f"invalid date value: {value!r}")


def _parse_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            normalized = value.replace("Z", "+00:00")
            return datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise CatalogImportError(f"invalid datetime value: {value!r}") from exc
    raise CatalogImportError(f"invalid datetime value: {value!r}")


def _upsert_brand(payload: dict[str, Any]) -> Brand:
    brand = Brand.query.filter_by(slug=payload["slug"]).one_or_none()
    if brand is None:
        brand = Brand(slug=payload["slug"])
        db.session.add(brand)

    brand.name_cn = payload["name_cn"]
    brand.name_en = payload.get("name_en")
    brand.display_name = payload["display_name"]
    brand.logo_url = payload.get("logo_url")
    brand.official_site = payload.get("official_site")
    brand.country_code = payload.get("country_code")
    brand.founded_year = _parse_int(payload["founded_year"]) if payload.get("founded_year") not in {None, ""} else None
    brand.brand_tier = payload.get("brand_tier")
    brand.intro_short = payload.get("intro_short")
    brand.intro_full = payload.get("intro_full")
    brand.sort_order = _parse_int(payload["sort_order"]) if payload.get("sort_order") not in {None, ""} else 0
    brand.is_active = _parse_bool(payload["is_active"]) if payload.get("is_active") not in {None, ""} else True
    return brand


def _upsert_cpu(payload: dict[str, Any]) -> Cpu:
    cpu = Cpu.query.filter_by(slug=payload["slug"]).one_or_none()
    if cpu is None:
        cpu = Cpu(slug=payload["slug"])
        db.session.add(cpu)

    cpu.vendor = payload["vendor"]
    cpu.model_name = payload["model_name"]
    cpu.display_name = payload["display_name"]
    cpu.architecture = payload.get("architecture")
    cpu.core_count = _parse_int(payload["core_count"]) if payload.get("core_count") not in {None, ""} else None
    cpu.thread_count = _parse_int(payload["thread_count"]) if payload.get("thread_count") not in {None, ""} else None
    cpu.base_freq_ghz = _parse_float(payload["base_freq_ghz"]) if payload.get("base_freq_ghz") not in {None, ""} else None
    cpu.boost_freq_ghz = _parse_float(payload["boost_freq_ghz"]) if payload.get("boost_freq_ghz") not in {None, ""} else None
    cpu.process_nm = _parse_int(payload["process_nm"]) if payload.get("process_nm") not in {None, ""} else None
    cpu.launch_date = _parse_date(payload["launch_date"]) if payload.get("launch_date") not in {None, ""} else None
    cpu.single_core_score = _parse_float(payload["single_core_score"])
    cpu.multi_core_score = _parse_float(payload["multi_core_score"])
    cpu.score_source = payload.get("score_source")
    cpu.score_date = _parse_date(payload["score_date"]) if payload.get("score_date") not in {None, ""} else None
    cpu.intro_short = payload.get("intro_short")
    cpu.intro_full = payload.get("intro_full")
    cpu.is_active = _parse_bool(payload["is_active"]) if payload.get("is_active") not in {None, ""} else True
    return cpu


def _upsert_router(payload: dict[str, Any]) -> Router:
    brand = Brand.query.filter_by(slug=payload["brand_slug"]).one_or_none()
    if brand is None:
        raise CatalogImportError(f"unknown brand_slug: {payload['brand_slug']}")

    cpu = Cpu.query.filter_by(slug=payload["cpu_slug"]).one_or_none()
    if cpu is None:
        raise CatalogImportError(f"unknown cpu_slug: {payload['cpu_slug']}")

    router = Router.query.filter_by(slug=payload["slug"]).one_or_none()
    if router is None:
        router = Router(slug=payload["slug"])
        db.session.add(router)

    router.brand = brand
    router.cpu = cpu
    router.model_name = payload["model_name"]
    router.display_name = payload["display_name"]
    router.normalized_model = payload.get("normalized_model")
    router.series_name = payload.get("series_name")
    router.product_type = payload.get("product_type", "router")
    router.positioning = payload.get("positioning")
    router.market_status = payload.get("market_status")
    router.release_date = _parse_date(payload["release_date"]) if payload.get("release_date") not in {None, ""} else None
    router.eol_date = _parse_date(payload["eol_date"]) if payload.get("eol_date") not in {None, ""} else None
    router.cover_image_url = payload.get("cover_image_url")
    router.gallery_json = _parse_jsonish(payload.get("gallery_json"))
    router.hero_summary = payload.get("hero_summary")
    router.is_recommended = _parse_bool(payload["is_recommended"]) if payload.get("is_recommended") not in {None, ""} else False
    router.is_featured = _parse_bool(payload["is_featured"]) if payload.get("is_featured") not in {None, ""} else False
    router.is_active = _parse_bool(payload["is_active"]) if payload.get("is_active") not in {None, ""} else True
    router.sort_order = _parse_int(payload["sort_order"]) if payload.get("sort_order") not in {None, ""} else 0
    return router


def _upsert_router_price(payload: dict[str, Any]) -> RouterPrice:
    router = Router.query.filter_by(slug=payload["router_slug"]).one_or_none()
    if router is None:
        raise CatalogImportError(f"unknown router_slug: {payload['router_slug']}")

    price_type = payload["price_type"]
    is_current = _parse_bool(payload["is_current"])
    if is_current:
        RouterPrice.query.filter_by(router_id=router.id, price_type=price_type, is_current=True).update(
            {"is_current": False},
            synchronize_session=False,
        )

    price = RouterPrice.query.filter_by(
        router_id=router.id,
        price_type=price_type,
        merchant=payload["merchant"],
        channel=payload.get("channel"),
        product_url=payload.get("product_url"),
    ).one_or_none()
    if price is None:
        price = RouterPrice(router=router)
        db.session.add(price)

    price.price_type = price_type
    price.merchant = payload["merchant"]
    price.channel = payload.get("channel")
    price.product_url = payload.get("product_url")
    price.affiliate_url = payload.get("affiliate_url")
    price.price_cny = _parse_int(payload["price_cny"])
    price.captured_at = _parse_datetime(payload["captured_at"]) if payload.get("captured_at") not in {None, ""} else None
    price.is_current = is_current
    return price


def _upsert_router_highlight(payload: dict[str, Any]) -> RouterHighlight:
    router = Router.query.filter_by(slug=payload["router_slug"]).one_or_none()
    if router is None:
        raise CatalogImportError(f"unknown router_slug: {payload['router_slug']}")

    highlight = RouterHighlight.query.filter_by(router_id=router.id, key=payload["key"]).one_or_none()
    if highlight is None:
        highlight = RouterHighlight(router=router)
        db.session.add(highlight)

    highlight.key = payload["key"]
    highlight.label = payload["label"]
    highlight.sort_order = _parse_int(payload["sort_order"]) if payload.get("sort_order") not in {None, ""} else 0
    return highlight


def _parse_jsonish(value: Any) -> Any:
    if value is None or value == "":
        return None
    if isinstance(value, (list, dict)):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError as exc:
            raise CatalogImportError(f"invalid json value: {value!r}") from exc
    raise CatalogImportError(f"invalid json value: {value!r}")
