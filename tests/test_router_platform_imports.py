import csv
import json
from io import StringIO


def _write_json_bundle(tmp_path):
    payload = {
        "brands": [
            {
                "slug": "asus",
                "name_cn": "华硕",
                "display_name": "ASUS",
                "logo_url": "https://example.com/asus.svg",
                "intro_short": "华硕路由器",
                "intro_full": "ASUS brand introduction for router selection",
            }
        ],
        "cpus": [
            {
                "slug": "bcm4916",
                "vendor": "Broadcom",
                "model_name": "BCM4916",
                "display_name": "Broadcom BCM4916",
                "single_core_score": 520,
                "multi_core_score": 1810,
            }
        ],
        "routers": [
            {
                "slug": "asus-rt-be88u",
                "brand_slug": "asus",
                "cpu_slug": "bcm4916",
                "model_name": "RT-BE88U",
                "display_name": "ASUS RT-BE88U",
            }
        ],
        "router_prices": [
            {
                "router_slug": "asus-rt-be88u",
                "price_type": "new",
                "merchant": "jd",
                "price_cny": 1999,
                "product_url": "https://item.jd.com/rt-be88u.html",
                "affiliate_url": "https://union.jd.com/rt-be88u",
                "is_current": True,
            }
        ],
        "router_highlights": [
            {
                "router_slug": "asus-rt-be88u",
                "key": "wifi7",
                "label": "WiFi 7",
            }
        ],
    }
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


def _write_csv_bundle(tmp_path):
    path = tmp_path / "catalog.csv"
    fieldnames = [
        "kind",
        "slug",
        "name",
        "router_slug",
        "price_type",
        "merchant",
        "price_cny",
        "product_url",
        "affiliate_url",
        "is_current",
        "key",
        "label",
    ]
    rows = [
        {"kind": "brand", "slug": "asus", "name": "ASUS"},
        {"kind": "cpu", "slug": "bcm4916", "name": "Broadcom BCM4916"},
        {"kind": "router", "slug": "asus-rt-be88u", "name": "ASUS RT-BE88U"},
        {
            "kind": "router_price",
            "router_slug": "asus-rt-be88u",
            "price_type": "new",
            "merchant": "jd",
            "price_cny": "1999",
            "product_url": "https://item.jd.com/rt-be88u.html",
            "affiliate_url": "https://union.jd.com/rt-be88u",
            "is_current": "true",
        },
        {
            "kind": "router_highlight",
            "router_slug": "asus-rt-be88u",
            "key": "wifi7",
            "label": "WiFi 7",
        },
    ]
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    path.write_text(buffer.getvalue(), encoding="utf-8")
    return path


def test_import_catalog_accepts_standardized_json_bundle(cli_runner, tmp_path):
    path = _write_json_bundle(tmp_path)

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code == 0


def test_import_catalog_accepts_standardized_csv_bundle(cli_runner, tmp_path):
    path = _write_csv_bundle(tmp_path)

    result = cli_runner.invoke(args=["import-catalog", str(path)])

    assert result.exit_code == 0
