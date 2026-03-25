from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def _column_map(inspector, table_name):
    return {column["name"]: column for column in inspector.get_columns(table_name)}


def _assert_columns_present(inspector, table_name, expected_columns):
    columns = _column_map(inspector, table_name)
    assert expected_columns.issubset(columns.keys())


def _assert_unique_constraint_columns(inspector, table_name, expected_columns):
    unique_sets = {tuple(constraint["column_names"]) for constraint in inspector.get_unique_constraints(table_name)}
    assert tuple(expected_columns) in unique_sets


def _assert_foreign_key(inspector, table_name, constrained_columns, referred_table, referred_columns):
    for fk in inspector.get_foreign_keys(table_name):
        if tuple(fk["constrained_columns"]) == tuple(constrained_columns):
            assert fk["referred_table"] == referred_table
            assert tuple(fk["referred_columns"]) == tuple(referred_columns)
            return
    assert False, f"missing foreign key on {table_name}: {constrained_columns} -> {referred_table}.{referred_columns}"


def test_alembic_upgrade_head_on_sqlite_file(tmp_path):
    db_path = tmp_path / "migration_test.db"
    alembic_ini = Path(__file__).resolve().parents[1] / "alembic.ini"

    config = Config(str(alembic_ini))
    config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

    command.upgrade(config, "head")

    assert db_path.exists()

    engine = create_engine(f"sqlite:///{db_path}")
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())

    expected_tables = {
        "alembic_version",
        "brands",
        "cpus",
        "routers",
        "router_specs",
        "router_prices",
        "router_highlights",
    }
    assert table_names == expected_tables

    _assert_columns_present(
        inspector,
        "brands",
        {"slug", "name_cn", "name_en", "display_name", "logo_url", "official_site", "country_code", "founded_year", "brand_tier", "intro_short", "intro_full", "sort_order", "is_active", "id", "created_at", "updated_at"},
    )
    _assert_columns_present(
        inspector,
        "cpus",
        {"slug", "vendor", "model_name", "display_name", "architecture", "core_count", "thread_count", "base_freq_ghz", "boost_freq_ghz", "process_nm", "launch_date", "single_core_score", "multi_core_score", "score_source", "score_date", "intro_short", "intro_full", "is_active", "id", "created_at", "updated_at"},
    )
    _assert_columns_present(
        inspector,
        "routers",
        {"brand_id", "cpu_id", "slug", "model_name", "display_name", "normalized_model", "series_name", "product_type", "positioning", "market_status", "release_date", "eol_date", "cover_image_url", "gallery_json", "hero_summary", "is_recommended", "is_featured", "is_active", "sort_order", "id", "created_at", "updated_at"},
    )
    _assert_columns_present(
        inspector,
        "router_specs",
        {"router_id", "wifi_generation", "wireless_be", "band_count", "supports_24ghz", "supports_5ghz", "supports_6ghz", "supports_mlo", "supports_320mhz", "rate_24_mbps", "rate_5_mbps", "rate_6_mbps", "cpu_model_text", "cpu_cores", "cpu_threads", "cpu_freq_ghz", "ram_mb", "flash_mb", "storage_mb", "wan_ports", "lan_ports", "wan_lan_combo_ports", "port_1g_count", "port_2_5g_count", "port_5g_count", "port_10g_count", "usb_ports", "usb_2_count", "usb_3_count", "antenna_count", "antenna_type", "max_theoretical_devices", "recommended_area_m2_min", "recommended_area_m2_max", "mesh_support", "ipv6_support", "link_aggregation_support", "dual_wan_support", "vpn_support", "adblock_support", "parental_control_support", "app_control_support", "flashable_status", "id", "created_at", "updated_at"},
    )
    _assert_columns_present(
        inspector,
        "router_prices",
        {"router_id", "price_type", "merchant", "channel", "product_url", "affiliate_url", "price_cny", "captured_at", "is_current", "id", "created_at", "updated_at"},
    )
    _assert_columns_present(
        inspector,
        "router_highlights",
        {"router_id", "key", "label", "sort_order", "id", "created_at", "updated_at"},
    )

    assert _column_map(inspector, "brands")["slug"]["nullable"] is False
    assert _column_map(inspector, "cpus")["vendor"]["nullable"] is False
    assert _column_map(inspector, "routers")["brand_id"]["nullable"] is False
    assert _column_map(inspector, "router_specs")["router_id"]["nullable"] is False
    assert _column_map(inspector, "router_prices")["price_type"]["nullable"] is False
    assert _column_map(inspector, "router_highlights")["key"]["nullable"] is False

    _assert_unique_constraint_columns(inspector, "brands", ["slug"])
    _assert_unique_constraint_columns(inspector, "cpus", ["slug"])
    _assert_unique_constraint_columns(inspector, "cpus", ["vendor", "model_name"])
    _assert_unique_constraint_columns(inspector, "routers", ["slug"])
    _assert_unique_constraint_columns(inspector, "routers", ["brand_id", "normalized_model"])
    _assert_unique_constraint_columns(inspector, "router_specs", ["router_id"])
    _assert_unique_constraint_columns(inspector, "router_highlights", ["router_id", "key"])

    _assert_foreign_key(inspector, "routers", ["brand_id"], "brands", ["id"])
    _assert_foreign_key(inspector, "routers", ["cpu_id"], "cpus", ["id"])
    _assert_foreign_key(inspector, "router_specs", ["router_id"], "routers", ["id"])
    _assert_foreign_key(inspector, "router_prices", ["router_id"], "routers", ["id"])
    _assert_foreign_key(inspector, "router_highlights", ["router_id"], "routers", ["id"])

    old_tables = {
        "cpu_aliases",
        "cpu_chips",
        "extracted_entities",
        "extraction_runs",
        "field_evidence",
        "raw_router_records",
        "router_commerce_links",
        "router_editorials",
        "router_firmware_supports",
        "router_models",
        "router_scores",
        "router_series",
        "router_source_links",
        "source_pages",
        "source_sites",
    }
    assert old_tables.isdisjoint(table_names)
