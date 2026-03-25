import csv
import json
from io import StringIO


def _catalog_payload(
    *,
    new_price_cny=1999,
    new_price_merchant="jd",
    new_price_is_current=True,
    used_price_cny=1350,
    used_price_merchant="jd",
    used_price_is_current=True,
):
    return {
        "brands": [
            {
                "slug": "asus",
                "name_cn": "华硕",
                "name_en": "ASUS",
                "display_name": "ASUS",
                "logo_url": "https://example.com/asus.svg",
                "official_site": "https://www.asus.com",
                "intro_short": "华硕路由器",
                "intro_full": "ASUS brand introduction for router selection",
                "sort_order": 1,
                "is_active": True,
            }
        ],
        "cpus": [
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
                "launch_date": "2024-01-01",
                "single_core_score": 520,
                "multi_core_score": 1810,
                "score_source": "public benchmark aggregate",
                "score_date": "2024-01-15",
                "intro_short": "适合路由器场景的 Broadcom SoC",
                "intro_full": "Broadcom BCM4916 is a router-focused platform used in high-end home networking devices.",
                "is_active": True,
            }
        ],
        "routers": [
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
                "release_date": "2024-01-01",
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
            }
        ],
        "router_prices": [
            {
                "router_slug": "asus-rt-be88u",
                "price_type": "new",
                "merchant": new_price_merchant,
                "channel": "listing",
                "product_url": "https://item.jd.com/rt-be88u.html",
                "affiliate_url": "https://union.jd.com/rt-be88u",
                "price_cny": new_price_cny,
                "captured_at": "2026-03-25T12:00:00+08:00",
                "is_current": new_price_is_current,
            },
            {
                "router_slug": "asus-rt-be88u",
                "price_type": "used",
                "merchant": used_price_merchant,
                "channel": "second_hand",
                "product_url": "https://item.jd.com/rt-be88u-used.html",
                "affiliate_url": "https://union.jd.com/rt-be88u-used",
                "price_cny": used_price_cny,
                "captured_at": "2026-03-25T12:00:00+08:00",
                "is_current": used_price_is_current,
            },
        ],
        "router_highlights": [
            {
                "router_slug": "asus-rt-be88u",
                "key": "wifi7",
                "label": "WiFi 7",
                "sort_order": 1,
            },
            {
                "router_slug": "asus-rt-be88u",
                "key": "port_10g",
                "label": "10G 网口",
                "sort_order": 2,
            },
        ],
    }


def _write_json_bundle(tmp_path, *, filename="catalog.json", **kwargs):
    path = tmp_path / filename
    path.write_text(json.dumps(_catalog_payload(**kwargs), ensure_ascii=False), encoding="utf-8")
    return path


def _write_csv_bundle(tmp_path, *, filename="catalog.csv", **kwargs):
    payload = _catalog_payload(**kwargs)
    rows = []
    for brand in payload["brands"]:
        rows.append({"kind": "brand", **brand})
    for cpu in payload["cpus"]:
        rows.append({"kind": "cpu", **cpu})
    for router in payload["routers"]:
        rows.append({"kind": "router", **router})
    for price in payload["router_prices"]:
        rows.append({"kind": "router_price", **price})
    for highlight in payload["router_highlights"]:
        rows.append({"kind": "router_highlight", **highlight})

    def _csv_value(value):
        if isinstance(value, (list, dict)):
            return json.dumps(value, ensure_ascii=False)
        if value is None:
            return ""
        return value

    rows = [{key: _csv_value(value) for key, value in row.items()} for row in rows]
    fieldnames = sorted({key for row in rows for key in row.keys()})
    fieldnames.remove("kind")
    fieldnames.insert(0, "kind")

    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    path = tmp_path / filename
    path.write_text(buffer.getvalue(), encoding="utf-8")
    return path


def test_import_catalog_accepts_standardized_json_bundle(cli_runner, db_session, tmp_path):
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice

    path = _write_json_bundle(tmp_path)

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code == 0

    brand = Brand.query.filter_by(slug="asus").one()
    cpu = Cpu.query.filter_by(slug="bcm4916").one()
    router = Router.query.filter_by(slug="asus-rt-be88u").one()
    prices = RouterPrice.query.filter_by(router_id=router.id).order_by(RouterPrice.id.asc()).all()
    highlights = RouterHighlight.query.filter_by(router_id=router.id).order_by(RouterHighlight.sort_order.asc()).all()

    assert brand.intro_short == "华硕路由器"
    assert cpu.single_core_score == 520
    assert router.brand_id == brand.id
    assert router.cpu_id == cpu.id
    assert len(prices) == 2
    assert [price.price_type for price in prices] == ["new", "used"]
    assert [price.is_current for price in prices] == [True, True]
    assert [highlight.label for highlight in highlights] == ["WiFi 7", "10G 网口"]


def test_import_catalog_accepts_standardized_csv_bundle(cli_runner, db_session, tmp_path):
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice

    path = _write_csv_bundle(tmp_path)

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code == 0

    assert Brand.query.filter_by(slug="asus").count() == 1
    assert Cpu.query.filter_by(slug="bcm4916").count() == 1
    router = Router.query.filter_by(slug="asus-rt-be88u").one()
    assert RouterPrice.query.filter_by(router_id=router.id).count() == 2
    assert RouterHighlight.query.filter_by(router_id=router.id).count() == 2


def test_import_catalog_replaces_current_price_state(cli_runner, db_session, tmp_path):
    from app.services.importers import import_catalog
    from app.models import Router, RouterPrice

    first_path = _write_json_bundle(
        tmp_path,
        filename="first-catalog.json",
        new_price_cny=1999,
        new_price_merchant="jd",
        new_price_is_current=True,
        used_price_cny=1350,
        used_price_merchant="jd",
        used_price_is_current=True,
    )
    second_path = _write_json_bundle(
        tmp_path,
        filename="second-catalog.json",
        new_price_cny=1899,
        new_price_merchant="tmall",
        new_price_is_current=True,
        used_price_cny=1280,
        used_price_merchant="xianyu",
        used_price_is_current=True,
    )

    import_catalog(first_path)
    import_catalog(second_path)

    router = Router.query.filter_by(slug="asus-rt-be88u").one()
    current_new_prices = RouterPrice.query.filter_by(router_id=router.id, price_type="new", is_current=True).all()
    old_new_prices = RouterPrice.query.filter_by(router_id=router.id, price_type="new", is_current=False).all()
    current_used_prices = RouterPrice.query.filter_by(router_id=router.id, price_type="used", is_current=True).all()
    old_used_prices = RouterPrice.query.filter_by(router_id=router.id, price_type="used", is_current=False).all()

    assert len(current_new_prices) == 1
    assert current_new_prices[0].merchant == "tmall"
    assert current_new_prices[0].price_cny == 1899
    assert len(old_new_prices) == 1
    assert old_new_prices[0].merchant == "jd"
    assert old_new_prices[0].price_cny == 1999
    assert len(current_used_prices) == 1
    assert current_used_prices[0].merchant == "xianyu"
    assert current_used_prices[0].price_cny == 1280
    assert len(old_used_prices) == 1
    assert old_used_prices[0].merchant == "jd"
    assert old_used_prices[0].price_cny == 1350


def test_import_catalog_rejects_missing_required_fields(cli_runner, tmp_path):
    payload = _catalog_payload()
    del payload["brands"][0]["slug"]
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code != 0
    assert "missing required field" in result.output


def test_import_catalog_rejects_unknown_foreign_keys(cli_runner, db_session, tmp_path):
    payload = _catalog_payload()
    payload["routers"][0]["brand_slug"] = "missing-brand"
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code != 0
    assert "unknown brand_slug" in result.output
