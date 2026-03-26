"""Schemas for APIFlask request validation and OpenAPI generation."""

from __future__ import annotations

from marshmallow import EXCLUDE, Schema, fields, pre_load, validate


class QuerySchema(Schema):
    class Meta:
        unknown = EXCLUDE


class PaginationMeta(Schema):
    page = fields.Int()
    page_size = fields.Int()
    pages = fields.Int(metadata={"description": "Total number of pages"})
    total = fields.Int(metadata={"description": "Total number of items"})
    has_next = fields.Bool()
    has_prev = fields.Bool()


class PriceInfo(Schema):
    merchant = fields.Str(allow_none=True)
    channel = fields.Str(allow_none=True)
    product_url = fields.Str(allow_none=True)
    affiliate_url = fields.Str(allow_none=True)
    price_cny = fields.Int(allow_none=True)
    captured_at = fields.Str(allow_none=True)
    is_current = fields.Bool(allow_none=True)


class Price(Schema):
    new = fields.Nested(PriceInfo, allow_none=True)
    used = fields.Nested(PriceInfo, allow_none=True)


class RouterListItem(Schema):
    id = fields.Int()
    slug = fields.Str()
    model_name = fields.Str(allow_none=True)
    display_name = fields.Str(allow_none=True)
    normalized_model = fields.Str(allow_none=True)
    brand = fields.Dict()
    cpu = fields.Dict(allow_none=True)
    price = fields.Nested(Price)
    tags = fields.List(fields.Str())
    summary_specs = fields.Dict()
    market_status = fields.Str(allow_none=True)
    cover_image_url = fields.Str(allow_none=True)
    hero_summary = fields.Str(allow_none=True)
    is_recommended = fields.Bool()
    is_featured = fields.Bool()


class RouterListResponse(Schema):
    items = fields.List(fields.Nested(RouterListItem))
    meta = fields.Nested(PaginationMeta)


class RouterDetailResponse(Schema):
    id = fields.Int()
    slug = fields.Str()
    display_name = fields.Str(allow_none=True)
    brand = fields.Dict()
    cpu = fields.Dict(allow_none=True)
    hero = fields.Dict()
    overview = fields.Dict()
    specs = fields.Dict()
    compare_fields = fields.Dict()
    price = fields.Nested(Price)
    tags = fields.List(fields.Str())


class RouterCompareResponse(Schema):
    routers = fields.List(fields.Dict())
    groups = fields.List(fields.Dict())


class BrandListItemResponse(Schema):
    slug = fields.Str()
    name_cn = fields.Str(allow_none=True)
    name_en = fields.Str(allow_none=True)
    display_name = fields.Str(allow_none=True)
    official_site = fields.Str(allow_none=True)
    logo_url = fields.Str(allow_none=True)
    country_code = fields.Str(allow_none=True)
    brand_tier = fields.Str(allow_none=True)
    intro_short = fields.Str(allow_none=True)
    intro_full = fields.Str(allow_none=True)
    router_count = fields.Int()


class BrandDetailResponse(BrandListItemResponse):
    pass


class BrandListResponse(Schema):
    items = fields.List(fields.Nested(BrandListItemResponse))
    meta = fields.Dict()


class CPUListItemResponse(Schema):
    id = fields.Int()
    slug = fields.Str()
    vendor = fields.Str(allow_none=True)
    model_name = fields.Str(allow_none=True)
    display_name = fields.Str(allow_none=True)
    architecture = fields.Str(allow_none=True)
    core_count = fields.Int(allow_none=True)
    thread_count = fields.Int(allow_none=True)
    base_freq_ghz = fields.Float(allow_none=True)
    boost_freq_ghz = fields.Float(allow_none=True)
    process_nm = fields.Int(allow_none=True)
    launch_date = fields.Str(allow_none=True)
    single_core_score = fields.Float(allow_none=True)
    multi_core_score = fields.Float(allow_none=True)
    score_source = fields.Str(allow_none=True)
    score_date = fields.Str(allow_none=True)
    intro_short = fields.Str(allow_none=True)
    intro_full = fields.Str(allow_none=True)


class CPUDetailResponse(CPUListItemResponse):
    pass


class CPUListResponse(Schema):
    items = fields.List(fields.Nested(CPUListItemResponse))
    meta = fields.Dict()


class RankingListResponse(Schema):
    items = fields.List(fields.Dict())
    meta = fields.Dict()


class MetaFiltersResponse(Schema):
    brands = fields.List(fields.Dict())
    price_ranges = fields.List(fields.Dict())
    interfaces = fields.List(fields.Dict())
    highlights = fields.List(fields.Dict())
    wifi_generations = fields.List(fields.Dict())


class RouterListQuery(QuerySchema):
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    page_size = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))
    brand = fields.Str(load_default=None, allow_none=True, metadata={"description": "Brand slug to filter"})
    cpu_slug = fields.Str(load_default=None, allow_none=True, metadata={"description": "CPU slug to filter"})
    wifi_gen = fields.Str(load_default=None, allow_none=True, metadata={"description": "WiFi generation"})
    price_min = fields.Int(load_default=None, allow_none=True, validate=validate.Range(min=0))
    price_max = fields.Int(load_default=None, allow_none=True, validate=validate.Range(min=0))
    has_2_5g = fields.Bool(load_default=None, allow_none=True)
    has_10g = fields.Bool(load_default=None, allow_none=True)
    mesh = fields.Bool(load_default=None, allow_none=True)
    usb = fields.Bool(load_default=None, allow_none=True)
    flashable = fields.Bool(load_default=None, allow_none=True)
    highlights = fields.Str(load_default=None, allow_none=True)

    @pre_load
    def load_page_size_alias(self, data, **kwargs):
        data = dict(data)
        if "page_size" not in data and "per_page" in data:
            data["page_size"] = data["per_page"]
        return data


class CPURankingsQuery(QuerySchema):
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))
    score_type = fields.Str(
        load_default="multi",
        validate=validate.OneOf(["single", "multi"]),
        metadata={"description": "Benchmark score type"},
    )


class RouterRankingsQuery(QuerySchema):
    rank_type = fields.Str(load_default="overall")
    limit = fields.Int(
        load_default=50,
        validate=validate.Range(min=1, max=100),
        metadata={"description": "Number of results"},
    )

    @pre_load
    def load_rank_type_alias(self, data, **kwargs):
        data = dict(data)
        if "rank_type" not in data and "type" in data:
            data["rank_type"] = data["type"]
        return data


class BrandRoutersQuery(QuerySchema):
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    page_size = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))

    @pre_load
    def load_page_size_alias(self, data, **kwargs):
        data = dict(data)
        if "page_size" not in data and "per_page" in data:
            data["page_size"] = data["per_page"]
        return data


class RouterCompareQuery(QuerySchema):
    slugs = fields.Str(
        required=True,
        validate=validate.Length(min=1),
        metadata={"description": "Comma-separated router slugs to compare"},
    )
