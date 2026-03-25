"""init schema

Revision ID: dfe22c8453a1
Revises:
Create Date: 2026-03-20 15:05:17.602833
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "dfe22c8453a1"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_pk_type = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade() -> None:
    op.create_table(
        "brands",
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("name_cn", sa.String(length=255), nullable=False),
        sa.Column("name_en", sa.String(length=255), nullable=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("logo_url", sa.String(length=1024), nullable=True),
        sa.Column("official_site", sa.String(length=1024), nullable=True),
        sa.Column("country_code", sa.String(length=16), nullable=True),
        sa.Column("founded_year", sa.SmallInteger(), nullable=True),
        sa.Column("brand_tier", sa.String(length=32), nullable=True),
        sa.Column("intro_short", sa.String(length=255), nullable=True),
        sa.Column("intro_full", sa.Text(), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "cpus",
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("vendor", sa.String(length=255), nullable=False),
        sa.Column("model_name", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=True),
        sa.Column("architecture", sa.String(length=64), nullable=True),
        sa.Column("core_count", sa.SmallInteger(), nullable=True),
        sa.Column("thread_count", sa.SmallInteger(), nullable=True),
        sa.Column("base_freq_ghz", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("boost_freq_ghz", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("process_nm", sa.SmallInteger(), nullable=True),
        sa.Column("launch_date", sa.Date(), nullable=True),
        sa.Column("single_core_score", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("multi_core_score", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("score_source", sa.String(length=255), nullable=True),
        sa.Column("score_date", sa.Date(), nullable=True),
        sa.Column("intro_short", sa.String(length=255), nullable=True),
        sa.Column("intro_full", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
        sa.UniqueConstraint("vendor", "model_name", name="uq_cpus_vendor_model_name"),
    )
    op.create_table(
        "routers",
        sa.Column("brand_id", _pk_type, nullable=False),
        sa.Column("cpu_id", _pk_type, nullable=True),
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("model_name", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("normalized_model", sa.String(length=255), nullable=True),
        sa.Column("series_name", sa.String(length=255), nullable=True),
        sa.Column("product_type", sa.String(length=32), nullable=False),
        sa.Column("positioning", sa.String(length=64), nullable=True),
        sa.Column("market_status", sa.String(length=32), nullable=True),
        sa.Column("release_date", sa.Date(), nullable=True),
        sa.Column("eol_date", sa.Date(), nullable=True),
        sa.Column("cover_image_url", sa.String(length=1024), nullable=True),
        sa.Column("gallery_json", sa.JSON(), nullable=True),
        sa.Column("hero_summary", sa.String(length=255), nullable=True),
        sa.Column("is_recommended", sa.Boolean(), nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["brand_id"], ["brands.id"]),
        sa.ForeignKeyConstraint(["cpu_id"], ["cpus.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("brand_id", "normalized_model", name="uq_routers_brand_id_normalized_model"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "router_specs",
        sa.Column("router_id", _pk_type, nullable=False),
        sa.Column("wifi_generation", sa.String(length=32), nullable=True),
        sa.Column("wireless_be", sa.Boolean(), nullable=True),
        sa.Column("band_count", sa.SmallInteger(), nullable=True),
        sa.Column("supports_24ghz", sa.Boolean(), nullable=True),
        sa.Column("supports_5ghz", sa.Boolean(), nullable=True),
        sa.Column("supports_6ghz", sa.Boolean(), nullable=True),
        sa.Column("supports_mlo", sa.Boolean(), nullable=True),
        sa.Column("supports_320mhz", sa.Boolean(), nullable=True),
        sa.Column("rate_24_mbps", sa.Integer(), nullable=True),
        sa.Column("rate_5_mbps", sa.Integer(), nullable=True),
        sa.Column("rate_6_mbps", sa.Integer(), nullable=True),
        sa.Column("cpu_model_text", sa.String(length=255), nullable=True),
        sa.Column("cpu_cores", sa.SmallInteger(), nullable=True),
        sa.Column("cpu_threads", sa.SmallInteger(), nullable=True),
        sa.Column("cpu_freq_ghz", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("ram_mb", sa.Integer(), nullable=True),
        sa.Column("flash_mb", sa.Integer(), nullable=True),
        sa.Column("storage_mb", sa.Integer(), nullable=True),
        sa.Column("wan_ports", sa.SmallInteger(), nullable=True),
        sa.Column("lan_ports", sa.SmallInteger(), nullable=True),
        sa.Column("wan_lan_combo_ports", sa.SmallInteger(), nullable=True),
        sa.Column("port_1g_count", sa.SmallInteger(), nullable=True),
        sa.Column("port_2_5g_count", sa.SmallInteger(), nullable=True),
        sa.Column("port_5g_count", sa.SmallInteger(), nullable=True),
        sa.Column("port_10g_count", sa.SmallInteger(), nullable=True),
        sa.Column("usb_ports", sa.SmallInteger(), nullable=True),
        sa.Column("usb_2_count", sa.SmallInteger(), nullable=True),
        sa.Column("usb_3_count", sa.SmallInteger(), nullable=True),
        sa.Column("antenna_count", sa.SmallInteger(), nullable=True),
        sa.Column("antenna_type", sa.String(length=32), nullable=True),
        sa.Column("max_theoretical_devices", sa.Integer(), nullable=True),
        sa.Column("recommended_area_m2_min", sa.Integer(), nullable=True),
        sa.Column("recommended_area_m2_max", sa.Integer(), nullable=True),
        sa.Column("mesh_support", sa.Boolean(), nullable=True),
        sa.Column("ipv6_support", sa.Boolean(), nullable=True),
        sa.Column("link_aggregation_support", sa.Boolean(), nullable=True),
        sa.Column("dual_wan_support", sa.Boolean(), nullable=True),
        sa.Column("vpn_support", sa.Boolean(), nullable=True),
        sa.Column("adblock_support", sa.Boolean(), nullable=True),
        sa.Column("parental_control_support", sa.Boolean(), nullable=True),
        sa.Column("app_control_support", sa.Boolean(), nullable=True),
        sa.Column("flashable_status", sa.String(length=32), nullable=True),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["router_id"], ["routers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("router_id"),
    )
    op.create_table(
        "router_prices",
        sa.Column("router_id", _pk_type, nullable=False),
        sa.Column("price_type", sa.String(length=16), nullable=False),
        sa.Column("merchant", sa.String(length=64), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=True),
        sa.Column("product_url", sa.String(length=1024), nullable=True),
        sa.Column("affiliate_url", sa.String(length=1024), nullable=True),
        sa.Column("price_cny", sa.Integer(), nullable=True),
        sa.Column("captured_at", sa.DateTime(), nullable=True),
        sa.Column("is_current", sa.Boolean(), nullable=False),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["router_id"], ["routers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "router_highlights",
        sa.Column("router_id", _pk_type, nullable=False),
        sa.Column("key", sa.String(length=64), nullable=False),
        sa.Column("label", sa.String(length=255), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("id", _pk_type, autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["router_id"], ["routers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("router_id", "key", name="uq_router_highlights_router_id_key"),
    )


def downgrade() -> None:
    op.drop_table("router_highlights")
    op.drop_table("router_prices")
    op.drop_table("router_specs")
    op.drop_table("routers")
    op.drop_table("cpus")
    op.drop_table("brands")
