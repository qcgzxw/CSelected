# APIFlask Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Migrate Router Database API from manual OpenAPI documentation to APIFlask framework with automatic spec generation and validation.

**Architecture:** Replace Flask with APIFlask, create Marshmallow schemas for all request/response types, migrate endpoints to decorator-based approach, remove manual documentation builders.

**Tech Stack:** APIFlask 2.0+, Marshmallow 3.0+, Flask (via APIFlask)

---

## File Structure

**Create:**
- `app/api/schemas.py` - All request/response Marshmallow schemas

**Modify:**
- `requirements.txt` - Add apiflask, marshmallow dependencies
- `app/__init__.py` - Use APIFlask instead of Flask, configure OpenAPI
- `app/api/routers.py` - Migrate 3 endpoints to decorator pattern
- `app/api/brands.py` - Migrate 3 endpoints to decorator pattern
- `app/api/cpus.py` - Migrate 4 endpoints to decorator pattern
- `app/api/rankings.py` - Migrate 1 endpoint to decorator pattern
- `app/api/meta.py` - Migrate 1 endpoint to decorator pattern
- `tests/test_api_docs.py` - Update for auto-generated OpenAPI
- `tests/test_api_routers.py` - Update for new response format + add validation tests
- `tests/test_api_brands.py` - Update for new response format
- `tests/test_api_cpus.py` - Update for new response format
- `tests/test_api_rankings.py` - Update for new response format

**Delete:**
- `app/api/docs.py` - Manual OpenAPI builder (replaced by APIFlask)
- `app/api/responses.py` - Response helpers (replaced by schemas)

---

## Task 1: Add Dependencies

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: Add APIFlask and Marshmallow to requirements**

```txt
# Add to requirements.txt
apiflask>=2.0.0
marshmallow>=3.0.0
```

- [ ] **Step 2: Install dependencies**

Run: `pip install -r requirements.txt`

Expected: Packages installed successfully

- [ ] **Step 3: Verify installation**

Run: `python -c "import apiflask; import marshmallow; print('OK')"`

Expected: "OK"

- [ ] **Step 4: Commit**

```bash
git add requirements.txt
git commit -m ":sparkles: (add apiflask and marshmallow dependencies)"
```

---

## Task 2: Create All Schemas

**Files:**
- Create: `app/api/schemas.py`

- [ ] **Step 1: Create schemas file with all request/response schemas**

```python
"""
APIFlask schemas for Router Database API.
All request and response schemas for automatic OpenAPI generation and validation.
"""

from marshmallow import Schema, fields, validate


# =============================================================================
# NESTED SCHEMAS
# =============================================================================

class BrandNested(Schema):
    """Brand nested in other responses."""
    id = fields.Int()
    slug = fields.Str()
    name = fields.Str()


class CPUNested(Schema):
    """CPU nested in other responses."""
    id = fields.Int()
    slug = fields.Str()
    model_name = fields.Str()


class PriceInfo(Schema):
    """Price information for new/used prices."""
    current = fields.Int(allow_none=True)
    original = fields.Int(allow_none=True)
    discount = fields.Int(allow_none=True)
    currency = fields.Str()


class Price(Schema):
    """Price bundle with new and used prices."""
    new = fields.Nested(PriceInfo, allow_none=True)
    used = fields.Nested(PriceInfo, allow_none=True)


class PaginationMeta(Schema):
    """Pagination metadata for list responses."""
    page = fields.Int()
    page_size = fields.Int()
    pages = fields.Int(description="Total number of pages")
    total = fields.Int(description="Total number of items")
    has_next = fields.Bool()
    has_prev = fields.Bool()


# =============================================================================
# ROUTER SCHEMAS
# =============================================================================

class SummarySpecs(Schema):
    """Router summary specs for list view."""
    wifi_generation = fields.Str(allow_none=True)
    band_count = fields.Int(allow_none=True)
    cpu_cores = fields.Int(allow_none=True)
    cpu_freq_ghz = fields.Float(allow_none=True)
    ram_mb = fields.Int(allow_none=True)
    port_2_5g_count = fields.Int(allow_none=True)
    port_10g_count = fields.Int(allow_none=True)
    usb_ports = fields.Str(allow_none=True)
    mesh_support = fields.Str(allow_none=True)
    flashable_status = fields.Str(allow_none=True)


class HeroSection(Schema):
    """Router hero section for detail view."""
    cover_image_url = fields.Str(allow_none=True)
    gallery = fields.List(fields.Str(), allow_none=True)
    hero_summary = fields.Str(allow_none=True)
    new_price_cny = fields.Float(allow_none=True)
    used_price_cny = fields.Float(allow_none=True)
    buy_url = fields.Str(allow_none=True)
    affiliate_url = fields.Str(allow_none=True)
    tags = fields.List(fields.Str(), allow_none=True)


class OverviewSection(Schema):
    """Router overview section for detail view."""
    model_name = fields.Str(allow_none=True)
    normalized_model = fields.Str(allow_none=True)
    series_name = fields.Str(allow_none=True)
    product_type = fields.Str(allow_none=True)
    positioning = fields.Str(allow_none=True)
    market_status = fields.Str(allow_none=True)
    release_date = fields.Str(allow_none=True)
    eol_date = fields.Str(allow_none=True)
    is_recommended = fields.Bool()
    is_featured = fields.Bool()


class SpecsSection(Schema):
    """Router full specs for detail view."""
    wifi_generation = fields.Str(allow_none=True)
    wireless_be = fields.Bool(allow_none=True)
    band_count = fields.Int(allow_none=True)
    supports_24ghz = fields.Bool(allow_none=True)
    supports_5ghz = fields.Bool(allow_none=True)
    supports_6ghz = fields.Bool(allow_none=True)
    supports_mlo = fields.Bool(allow_none=True)
    supports_320mhz = fields.Bool(allow_none=True)
    rate_24_mbps = fields.Int(allow_none=True)
    rate_5_mbps = fields.Int(allow_none=True)
    rate_6_mbps = fields.Int(allow_none=True)
    cpu_model_text = fields.Str(allow_none=True)
    cpu_cores = fields.Int(allow_none=True)
    cpu_threads = fields.Int(allow_none=True)
    cpu_freq_ghz = fields.Float(allow_none=True)
    ram_mb = fields.Int(allow_none=True)
    flash_mb = fields.Int(allow_none=True)
    storage_mb = fields.Int(allow_none=True)
    wan_ports = fields.Int(allow_none=True)
    lan_ports = fields.Int(allow_none=True)
    wan_lan_combo_ports = fields.Int(allow_none=True)
    port_1g_count = fields.Int(allow_none=True)
    port_2_5g_count = fields.Int(allow_none=True)
    port_5g_count = fields.Int(allow_none=True)
    port_10g_count = fields.Int(allow_none=True)
    usb_ports = fields.Str(allow_none=True)
    usb_2_count = fields.Int(allow_none=True)
    usb_3_count = fields.Int(allow_none=True)
    antenna_count = fields.Int(allow_none=True)
    antenna_type = fields.Str(allow_none=True)
    max_theoretical_devices = fields.Int(allow_none=True)
    recommended_area_m2_min = fields.Int(allow_none=True)
    recommended_area_m2_max = fields.Int(allow_none=True)
    mesh_support = fields.Str(allow_none=True)
    ipv6_support = fields.Bool(allow_none=True)
    link_aggregation_support = fields.Bool(allow_none=True)
    dual_wan_support = fields.Bool(allow_none=True)
    vpn_support = fields.Bool(allow_none=True)
    adblock_support = fields.Bool(allow_none=True)
    parental_control_support = fields.Bool(allow_none=True)
    app_control_support = fields.Bool(allow_none=True)
    flashable_status = fields.Str(allow_none=True)


class CompareFields(Schema):
    """Router comparison fields."""
    new_price_cny = fields.Float(allow_none=True)
    used_price_cny = fields.Float(allow_none=True)
    wifi_generation = fields.Str(allow_none=True)
    band_count = fields.Int(allow_none=True)
    cpu_model_text = fields.Str(allow_none=True)
    cpu_cores = fields.Int(allow_none=True)
    cpu_freq_ghz = fields.Float(allow_none=True)
    cpu_single_core_score = fields.Float(allow_none=True)
    cpu_multi_core_score = fields.Float(allow_none=True)
    ram_mb = fields.Int(allow_none=True)
    flash_mb = fields.Int(allow_none=True)
    port_1g_count = fields.Int(allow_none=True)
    port_2_5g_count = fields.Int(allow_none=True)
    port_5g_count = fields.Int(allow_none=True)
    port_10g_count = fields.Int(allow_none=True)
    usb_ports = fields.Str(allow_none=True)
    mesh_support = fields.Str(allow_none=True)
    flashable_status = fields.Str(allow_none=True)


class RouterListItem(Schema):
    """Router item in list responses."""
    id = fields.Int()
    slug = fields.Str()
    model_name = fields.Str()
    display_name = fields.Str()
    normalized_model = fields.Str()
    brand = fields.Nested(BrandNested)
    cpu = fields.Nested(CPUNested, allow_none=True)
    price = fields.Nested(Price, allow_none=True)
    tags = fields.List(fields.Str())
    summary_specs = fields.Nested(SummarySpecs)
    market_status = fields.Str()
    cover_image_url = fields.Str(allow_none=True)
    hero_summary = fields.Str(allow_none=True)
    is_recommended = fields.Bool()
    is_featured = fields.Bool()


class RouterListResponse(Schema):
    """Response for router list endpoint."""
    items = fields.List(fields.Nested(RouterListItem))
    meta = fields.Nested(PaginationMeta)


class RouterDetailResponse(Schema):
    """Response for router detail endpoint."""
    id = fields.Int()
    slug = fields.Str()
    display_name = fields.Str()
    brand = fields.Nested(BrandNested)
    cpu = fields.Nested(CPUNested, allow_none=True)
    hero = fields.Nested(HeroSection)
    overview = fields.Nested(OverviewSection)
    specs = fields.Nested(SpecsSection)
    compare_fields = fields.Nested(CompareFields)


class RouterCompareResponse(Schema):
    """Response for router compare endpoint."""
    routers = fields.List(fields.Nested(RouterDetailResponse))


# =============================================================================
# BRAND SCHEMAS
# =============================================================================

class BrandDetailResponse(Schema):
    """Response for brand detail endpoint."""
    id = fields.Int()
    slug = fields.Str()
    name = fields.Str()


class BrandListResponse(Schema):
    """Response for brand list endpoint."""
    items = fields.List(fields.Nested(BrandDetailResponse))


# =============================================================================
# CPU SCHEMAS
# =============================================================================

class CPUDetailResponse(Schema):
    """Response for CPU detail endpoint."""
    id = fields.Int()
    slug = fields.Str()
    model_name = fields.Str()


class CPUListResponse(Schema):
    """Response for CPU list endpoint."""
    items = fields.List(fields.Nested(CPUDetailResponse))


# =============================================================================
# REQUEST QUERY SCHEMAS
# =============================================================================

class RouterListQuery(Schema):
    """Query parameters for router list endpoint."""
    # Pagination
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    page_size = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))

    # Filters
    brand = fields.Str(metadata={"description": "Brand slug to filter"})
    cpu_slug = fields.Str(metadata={"description": "CPU slug to filter"})
    wifi_gen = fields.Str(metadata={"description": "WiFi generation"})

    # Price range
    price_min = fields.Int(load_default=None, validate=validate.Range(min=0))
    price_max = fields.Int(load_default=None, validate=validate.Range(min=0))

    # Boolean filters
    has_2_5g = fields.Bool(load_default=None)
    has_10g = fields.Bool(load_default=None)
    mesh = fields.Bool(load_default=None)
    usb = fields.Bool(load_default=None)
    flashable = fields.Bool(load_default=None)
    highlights = fields.Bool(load_default=None)


class CPURankingsQuery(Schema):
    """Query parameters for CPU rankings endpoint."""
    # Pagination
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))

    # Filters
    score_type = fields.Str(
        load_default="multi",
        validate=validate.OneOf(["single", "multi"]),
        metadata={"description": "Benchmark score type"}
    )


class RouterRankingsQuery(Schema):
    """Query parameters for router rankings endpoint."""
    rank_type = fields.Str(load_default="overall")
    limit = fields.Int(
        load_default=50,
        validate=validate.Range(min=1, max=100),
        metadata={"description": "Number of results"}
    )


class BrandRoutersQuery(Schema):
    """Query parameters for brand routers endpoint."""
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    page_size = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))


class RouterCompareQuery(Schema):
    """Query parameters for router compare endpoint."""
    slugs = fields.Str(
        required=True,
        metadata={"description": "Comma-separated router slugs to compare"}
    )
```

- [ ] **Step 2: Verify schemas import correctly**

Run: `python -c "from app.api.schemas import RouterListQuery, RouterListResponse; print('OK')"`

Expected: "OK"

- [ ] **Step 3: Commit**

```bash
git add app/api/schemas.py
git commit -m ":sparkles: (add all APIFlask schemas)"
```

---

## Task 3: Update App Initialization

**Files:**
- Modify: `app/__init__.py`

- [ ] **Step 1: Read current app initialization**

Run: Read `app/__init__.py` to understand current structure

- [ ] **Step 2: Replace Flask with APIFlask and add configuration**

```python
from apiflask import APIFlask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    """Create and configure the Flask application."""
    app = APIFlask(__name__)

    # Load configuration
    app.config.from_object("app.config.Config")

    # APIFlask OpenAPI configuration
    app.config["API_TITLE"] = "Router Database API"
    app.config["API_VERSION"] = "1.0"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/api"
    app.config["OPENAPI_JSON_PATH"] = "openapi.json"
    app.config["OPENAPI_REDOC_PATH"] = None  # Disable ReDoc, use Swagger UI
    app.config["DOCS_PATH"] = "apidocs"  # Swagger UI at /api/apidocs

    # API tags for organization
    app.config["API_TAGS"] = [
        {"name": "Routers", "description": "Router operations"},
        {"name": "Brands", "description": "Brand operations"},
        {"name": "CPUs", "description": "CPU operations"},
        {"name": "Rankings", "description": "Ranking operations"},
        {"name": "Meta", "description": "Metadata operations"},
    ]

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register routes (APIFlask doesn't use blueprints the same way)
    # Routes will be registered directly on app in their respective files
    with app.app_context():
        from app.api import routers, brands, cpus, rankings, meta

    return app
```

- [ ] **Step 3: Test app initialization**

Run: `python -c "from app import create_app; app = create_app(); print('OK')"`

Expected: "OK"

- [ ] **Step 4: Commit**

```bash
git add app/__init__.py
git commit -m ":necktie: (migrate to APIFlask)"
```

---

## Task 4: Migrate Routers API

**Files:**
- Modify: `app/api/routers.py`
- Modify: `tests/test_api_routers.py`

- [ ] **Step 1: Read current routers.py**

Run: Read `app/api/routers.py` to understand current implementation

- [ ] **Step 2: Write test for router list endpoint with validation**

In `tests/test_api_routers.py`, add:

```python
def test_router_list_validation_invalid_page(client):
    """Test that invalid page parameter returns 422."""
    response = client.get("/api/routers?page=-1")
    assert response.status_code == 422
    data = response.get_json()
    assert "detail" in data
    assert "page" in data["detail"]["messages"]


def test_router_list_validation_invalid_page_size(client):
    """Test that invalid page_size parameter returns 422."""
    response = client.get("/api/routers?page_size=200")
    assert response.status_code == 422
    data = response.get_json()
    assert "detail" in data
    assert "page_size" in data["detail"]["messages"]
```

- [ ] **Step 3: Run tests to see they fail (missing validation)**

Run: `pytest tests/test_api_routers.py::test_router_list_validation_invalid_page -v`

Expected: FAIL (validation not implemented yet)

- [ ] **Step 4: Migrate router list endpoint to APIFlask**

In `app/api/routers.py`:

```python
from apiflask import APIBlueprint
from flask import current_app

from app.api.schemas import (
    RouterListQuery,
    RouterListResponse,
    RouterDetailResponse,
    RouterCompareQuery,
    RouterCompareResponse,
)
from app.services.query.router_query_service import (
    list_routers,
    serialize_router_detail,
    get_router_comparison,
)

# Create APIBlueprint for routers
routers_bp = APIBlueprint("routers", __name__, tag="Routers")


@routers_bp.get("/api/routers")
@routers_bp.input(RouterListQuery, location="query")
@routers_bp.output(RouterListResponse)
def get_routers(query_data):
    """Get paginated list of routers with optional filters."""
    # APIFlask validates and provides query_data dict
    result = list_routers(**query_data)
    return result


@routers_bp.get("/api/routers/<string:slug>")
@routers_bp.output(RouterDetailResponse)
def get_router(slug):
    """Get detailed information for a specific router."""
    result = serialize_router_detail(slug)
    return result


@routers_bp.get("/api/routers/compare")
@routers_bp.input(RouterCompareQuery, location="query")
@routers_bp.output(RouterCompareResponse)
def compare_routers(query_data):
    """Compare multiple routers side by side."""
    slugs = query_data["slugs"].split(",")
    result = get_router_comparison(slugs)
    return result
```

- [ ] **Step 5: Update app initialization to register routers blueprint**

In `app/__init__.py`, update the route registration:

```python
def create_app():
    # ... existing code ...

    with app.app_context():
        from app.api.routers import routers_bp
        app.register_blueprint(routers_bp)

        # Import other API modules
        from app.api import brands, cpus, rankings, meta

    return app
```

- [ ] **Step 6: Run validation tests**

Run: `pytest tests/test_api_routers.py::test_router_list_validation -v`

Expected: PASS

- [ ] **Step 7: Update existing router tests for new response format**

In `tests/test_api_routers.py`, update tests:

```python
def test_get_routers_list(client):
    """Test router list endpoint returns paginated results."""
    response = client.get("/api/routers")
    assert response.status_code == 200
    data = response.get_json()

    # Check response structure
    assert "items" in data
    assert "meta" in data
    assert isinstance(data["items"], list)
    assert "page" in data["meta"]
    assert "total" in data["meta"]


def test_get_router_detail(client):
    """Test router detail endpoint."""
    # First get a router slug from the list
    list_response = client.get("/api/routers?per_page=1")
    assert list_response.status_code == 200
    router_data = list_response.get_json()

    if router_data["items"]:
        slug = router_data["items"][0]["slug"]
        response = client.get(f"/api/routers/{slug}")
        assert response.status_code == 200
        data = response.get_json()
        assert "id" in data
        assert "slug" in data
```

- [ ] **Step 8: Run all router tests**

Run: `pytest tests/test_api_routers.py -v`

Expected: All PASS

- [ ] **Step 9: Commit**

```bash
git add app/api/routers.py app/__init__.py tests/test_api_routers.py
git commit -m ":children_crossing: (migrate routers API to APIFlask)"
```

---

## Task 5: Migrate Brands API

**Files:**
- Modify: `app/api/brands.py`
- Modify: `tests/test_api_brands.py`

- [ ] **Step 1: Read current brands.py**

Run: Read `app/api/brands.py`

- [ ] **Step 2: Migrate brands endpoints to APIFlask**

In `app/api/brands.py`:

```python
from apiflask import APIBlueprint

from app.api.schemas import (
    BrandListResponse,
    BrandDetailResponse,
    BrandRoutersQuery,
    RouterListResponse,
)
from app.services.query.brand_query_service import (
    list_brands,
    get_brand_by_slug,
    list_routers_by_brand,
)

brands_bp = APIBlueprint("brands", __name__, tag="Brands")


@brands_bp.get("/api/brands")
@brands_bp.output(BrandListResponse)
def get_brands():
    """Get list of all brands."""
    result = list_brands()
    return {"items": result}


@brands_bp.get("/api/brands/<string:slug>")
@brands_bp.output(BrandDetailResponse)
def get_brand(slug):
    """Get brand details by slug."""
    result = get_brand_by_slug(slug)
    return result


@brands_bp.get("/api/brands/<string:slug>/routers")
@brands_bp.input(BrandRoutersQuery, location="query")
@brands_bp.output(RouterListResponse)
def get_brand_routers(slug, query_data):
    """Get paginated list of routers for a brand."""
    # Handle backward compatibility with per_page parameter
    page_size = query_data.get("page_size", query_data.get("per_page", 20))

    result = list_routers_by_brand(
        brand_slug=slug,
        page=query_data.get("page", 1),
        page_size=page_size,
    )
    return result
```

- [ ] **Step 3: Register brands blueprint**

In `app/__init__.py`:

```python
with app.app_context():
    from app.api.routers import routers_bp
    from app.api.brands import brands_bp
    app.register_blueprint(routers_bp)
    app.register_blueprint(brands_bp)

    from app.api import cpus, rankings, meta
```

- [ ] **Step 4: Update brands tests**

In `tests/test_api_brands.py`:

```python
def test_get_brands_list(client):
    """Test brands list endpoint."""
    response = client.get("/api/brands")
    assert response.status_code == 200
    data = response.get_json()
    assert "items" in data
    assert isinstance(data["items"], list)


def test_get_brand_routers(client):
    """Test brand routers endpoint with pagination."""
    # First get a brand slug
    brands_response = client.get("/api/brands")
    assert brands_response.status_code == 200
    brands_data = brands_response.get_json()

    if brands_data["items"]:
        slug = brands_data["items"][0]["slug"]
        response = client.get(f"/api/brands/{slug}/routers")
        assert response.status_code == 200
        data = response.get_json()
        assert "items" in data
        assert "meta" in data
```

- [ ] **Step 5: Run brands tests**

Run: `pytest tests/test_api_brands.py -v`

Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add app/api/brands.py app/__init__.py tests/test_api_brands.py
git commit -m ":children_crossing: (migrate brands API to APIFlask)"
```

---

## Task 6: Migrate CPUs API

**Files:**
- Modify: `app/api/cpus.py`
- Modify: `tests/test_api_cpus.py`

- [ ] **Step 1: Read current cpus.py**

Run: Read `app/api/cpus.py`

- [ ] **Step 2: Write test for CPU rankings validation**

In `tests/test_api_cpus.py`:

```python
def test_cpu_rankings_validation_invalid_score_type(client):
    """Test that invalid score_type returns 422."""
    response = client.get("/api/cpus/rankings?score_type=invalid")
    assert response.status_code == 422
    data = response.get_json()
    assert "detail" in data


def test_cpu_rankings_validation_invalid_page(client):
    """Test that invalid page parameter returns 422."""
    response = client.get("/api/cpus/rankings?page=-1")
    assert response.status_code == 422
```

- [ ] **Step 3: Migrate CPUs endpoints to APIFlask**

In `app/api/cpus.py`:

```python
from apiflask import APIBlueprint

from app.api.schemas import (
    CPUListResponse,
    CPUDetailResponse,
    CPURankingsQuery,
    RouterListResponse,
)
from app.services.query.cpu_query_service import (
    list_cpus,
    get_cpu_by_slug,
    get_cpu_rankings,
    list_routers_by_cpu,
)

cpus_bp = APIBlueprint("cpus", __name__, tag="CPUs")


@cpus_bp.get("/api/cpus")
@cpus_bp.output(CPUListResponse)
def get_cpus():
    """Get list of all CPUs."""
    result = list_cpus()
    return {"items": result}


@cpus_bp.get("/api/cpus/rankings")
@cpus_bp.input(CPURankingsQuery, location="query")
@cpus_bp.output(CPUListResponse)
def get_cpu_rankings_list(query_data):
    """Get CPU rankings with optional pagination and score type filter."""
    result = get_cpu_rankings(
        score_type=query_data.get("score_type", "multi"),
        page=query_data.get("page", 1),
        per_page=query_data.get("per_page", 20),
    )
    return result


@cpus_bp.get("/api/cpus/<string:slug>")
@cpus_bp.output(CPUDetailResponse)
def get_cpu(slug):
    """Get CPU details by slug."""
    result = get_cpu_by_slug(slug)
    return result


@cpus_bp.get("/api/cpus/<string:slug>/routers")
@cpus_bp.output(RouterListResponse)
def get_cpu_routers(slug):
    """Get routers using this CPU."""
    result = list_routers_by_cpu(cpu_slug=slug)
    return result
```

- [ ] **Step 4: Register CPUs blueprint**

In `app/__init__.py`:

```python
with app.app_context():
    from app.api.routers import routers_bp
    from app.api.brands import brands_bp
    from app.api.cpus import cpus_bp
    app.register_blueprint(routers_bp)
    app.register_blueprint(brands_bp)
    app.register_blueprint(cpus_bp)

    from app.api import rankings, meta
```

- [ ] **Step 5: Update CPUs tests**

In `tests/test_api_cpus.py`, update for new response format

- [ ] **Step 6: Run CPUs tests**

Run: `pytest tests/test_api_cpus.py -v`

Expected: All PASS

- [ ] **Step 7: Commit**

```bash
git add app/api/cpus.py app/__init__.py tests/test_api_cpus.py
git commit -m ":children_crossing: (migrate CPUs API to APIFlask)"
```

---

## Task 7: Migrate Rankings API

**Files:**
- Modify: `app/api/rankings.py`
- Modify: `tests/test_api_rankings.py`

- [ ] **Step 1: Read current rankings.py**

Run: Read `app/api/rankings.py`

- [ ] **Step 2: Write test for rankings validation**

In `tests/test_api_rankings.py`:

```python
def test_router_rankings_validation_invalid_limit(client):
    """Test that invalid limit returns 422."""
    response = client.get("/api/rankings/routers?limit=200")
    assert response.status_code == 422
    data = response.get_json()
    assert "detail" in data
```

- [ ] **Step 3: Migrate rankings endpoint to APIFlask**

In `app/api/rankings.py`:

```python
from apiflask import APIBlueprint

from app.api.schemas import RouterRankingsQuery, RouterListResponse
from app.services.query.ranking_service import get_router_rankings

rankings_bp = APIBlueprint("rankings", __name__, tag="Rankings")


@rankings_bp.get("/api/rankings/routers")
@rankings_bp.input(RouterRankingsQuery, location="query")
@rankings_bp.output(RouterListResponse)
def get_router_rankings_list(query_data):
    """Get router rankings with optional type and limit."""
    result = get_router_rankings(
        rank_type=query_data.get("rank_type", "overall"),
        limit=query_data.get("limit", 50),
    )
    return result
```

- [ ] **Step 4: Register rankings blueprint**

In `app/__init__.py`:

```python
with app.app_context():
    from app.api.routers import routers_bp
    from app.api.brands import brands_bp
    from app.api.cpus import cpus_bp
    from app.api.rankings import rankings_bp
    app.register_blueprint(routers_bp)
    app.register_blueprint(brands_bp)
    app.register_blueprint(cpus_bp)
    app.register_blueprint(rankings_bp)

    from app.api import meta
```

- [ ] **Step 5: Run rankings tests**

Run: `pytest tests/test_api_rankings.py -v`

Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add app/api/rankings.py app/__init__.py tests/test_api_rankings.py
git commit -m ":children_crossing: (migrate rankings API to APIFlask)"
```

---

## Task 8: Migrate Meta API

**Files:**
- Modify: `app/api/meta.py`
- Modify: `tests/test_api_meta.py` (if exists)

- [ ] **Step 1: Read current meta.py**

Run: Read `app/api/meta.py`

- [ ] **Step 2: Migrate meta endpoint to APIFlask**

In `app/api/meta.py`:

```python
from apiflask import APIBlueprint
from marshmallow import Schema, fields

from app.services.query.router_filters_service import get_router_filters


class RouterFiltersResponse(Schema):
    """Response for router filters metadata."""
    brands = fields.List(fields.Str())
    wifi_gens = fields.List(fields.Str())
    cpu_slugs = fields.List(fields.Str())


meta_bp = APIBlueprint("meta", __name__, tag="Meta")


@meta_bp.get("/api/router-filters")
@meta_bp.output(RouterFiltersResponse)
def get_router_filters_meta():
    """Get available filter options for router queries."""
    result = get_router_filters()
    return result
```

- [ ] **Step 3: Register meta blueprint**

In `app/__init__.py`:

```python
with app.app_context():
    from app.api.routers import routers_bp
    from app.api.brands import brands_bp
    from app.api.cpus import cpus_bp
    from app.api.rankings import rankings_bp
    from app.api.meta import meta_bp

    app.register_blueprint(routers_bp)
    app.register_blueprint(brands_bp)
    app.register_blueprint(cpus_bp)
    app.register_blueprint(rankings_bp)
    app.register_blueprint(meta_bp)
```

- [ ] **Step 4: Run meta tests**

Run: `pytest tests/test_api_meta.py tests/test_api_router_filters.py -v`

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add app/api/meta.py app/__init__.py
git commit -m ":children_crossing: (migrate meta API to APIFlask)"
```

---

## Task 9: Delete Legacy Code

**Files:**
- Delete: `app/api/docs.py`
- Delete: `app/api/responses.py`

- [ ] **Step 1: Verify docs.py is no longer needed**

Run: `grep -r "from app.api.docs import" app/ tests/`

Expected: No matches

- [ ] **Step 2: Verify responses.py is no longer needed**

Run: `grep -r "from app.api.responses import" app/ tests/`

Expected: No matches

- [ ] **Step 3: Delete docs.py**

```bash
git rm app/api/docs.py
```

- [ ] **Step 4: Delete responses.py**

```bash
git rm app/api/responses.py
```

- [ ] **Step 5: Commit deletion**

```bash
git commit -m ":fire: (remove manual OpenAPI builder and response helpers)"
```

---

## Task 10: Update API Docs Tests

**Files:**
- Modify: `tests/test_api_docs.py`

- [ ] **Step 1: Read current test_api_docs.py**

Run: Read `tests/test_api_docs.py`

- [ ] **Step 2: Update tests for auto-generated OpenAPI**

In `tests/test_api_docs.py`:

```python
def test_openapi_json_endpoint(client):
    """Test OpenAPI JSON spec endpoint exists and is valid."""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    spec = response.get_json()
    assert spec["openapi"] == "3.0.3"
    assert "paths" in spec
    assert "/api/routers" in spec["paths"]


def test_swagger_ui_endpoint(client):
    """Test Swagger UI is accessible."""
    response = client.get("/api/apidocs")
    assert response.status_code == 200
    assert b"swagger" in response.data.lower()


def test_openapi_spec_has_all_parameters(client):
    """Test that OpenAPI spec documents all router list parameters."""
    response = client.get("/api/openapi.json")
    spec = response.get_json()

    # Get router list endpoint parameters
    params = spec["paths"]["/api/routers"]["get"]["parameters"]
    param_names = [p["name"] for p in params]

    # Check all documented parameters
    expected_params = [
        "page",
        "page_size",
        "brand",
        "cpu_slug",
        "wifi_gen",
        "price_min",
        "price_max",
        "has_2_5g",
        "has_10g",
        "mesh",
        "usb",
        "flashable",
        "highlights",
    ]

    for param in expected_params:
        assert param in param_names, f"Missing parameter: {param}"


def test_openapi_spec_has_response_schemas(client):
    """Test that OpenAPI spec documents response schemas."""
    response = client.get("/api/openapi.json")
    spec = response.get_json()

    # Check router list response schema
    assert "components" in spec
    assert "schemas" in spec["components"]
    assert "RouterListResponse" in spec["components"]["schemas"]
    assert "RouterDetailResponse" in spec["components"]["schemas"]
```

- [ ] **Step 3: Run API docs tests**

Run: `pytest tests/test_api_docs.py -v`

Expected: All PASS

- [ ] **Step 4: Commit**

```bash
git add tests/test_api_docs.py
git commit -m ":pencil: (update API docs tests for APIFlask)"
```

---

## Task 11: Run Full Test Suite

**Files:**
- All test files

- [ ] **Step 1: Run all tests**

Run: `pytest tests/ -v`

Expected: All tests PASS

- [ ] **Step 2: Fix any failing tests**

If tests fail, fix them incrementally and re-run

- [ ] **Step 3: Commit any fixes**

```bash
git add tests/
git commit -m ":bug: (fix tests for APIFlask migration)"
```

---

## Task 12: Manual Verification

**Files:**
- None (manual testing)

- [ ] **Step 1: Start the development server**

Run: `flask run` or your app's run command

- [ ] **Step 2: Access Swagger UI**

Open browser: `http://localhost:5000/api/apidocs`

Expected: Swagger UI loads with all endpoints documented

- [ ] **Step 3: Test router list endpoint in Swagger UI**

Click on `/api/routers` → "Try it out" → "Execute"

Expected: Valid JSON response with items and meta

- [ ] **Step 4: Test validation in Swagger UI**

Enter invalid parameter (e.g., `page=-1`)

Expected: 422 error with validation message

- [ ] **Step 5: Verify OpenAPI JSON**

Open: `http://localhost:5000/api/openapi.json`

Expected: Valid OpenAPI 3.0.3 spec JSON

---

## Task 13: Update Documentation

**Files:**
- Create/update: Project documentation (optional)

- [ ] **Step 1: Update README or docs if needed**

If the project has documentation about API, update it to reflect APIFlask usage

- [ ] **Step 2: Commit documentation updates**

```bash
git add docs/ README.md
git commit -m ":pencil: (update documentation for APIFlask)"
```

---

## Success Criteria Checklist

Before marking this plan complete, verify:

- [ ] All endpoints migrated to APIFlask decorators
- [ ] All request parameters documented in OpenAPI spec (check `/api/openapi.json`)
- [ ] All response schemas documented in OpenAPI spec
- [ ] Automatic validation working for all parameters
- [ ] All tests passing (run `pytest tests/ -v`)
- [ ] Swagger UI functional at `/api/apidocs`
- [ ] OpenAPI JSON available at `/api/openapi.json`
- [ ] Manual OpenAPI builder (`docs.py`) removed
- [ ] Response helpers (`responses.py`) removed
- [ ] Code is cleaner and more maintainable

---

## Notes for Implementer

1. **Test frequently**: After each endpoint migration, run tests to ensure nothing broke
2. **Use TDD**: Write failing tests for validation before implementing schemas
3. **Keep commits small**: Commit after each logical unit of work
4. **Check OpenAPI spec**: After migration, check `/api/openapi.json` to verify all parameters are documented
5. **Service layer unchanged**: The query services don't need modification - only the API layer changes
6. **Backward compatibility**: Some endpoints accept both `page_size` and `per_page` - handle this in endpoint code

---

## Troubleshooting

**If tests fail after migration:**
- Check that blueprint is registered in `app/__init__.py`
- Verify schema field names match what the service returns
- Check that all imports are correct

**If Swagger UI doesn't load:**
- Verify APIFlask config in `app/__init__.py`
- Check that `OPENAPI_URL_PREFIX` is set to `/api`
- Ensure `DOCS_PATH` is set to `apidocs`

**If validation doesn't work:**
- Check that `@app.input()` decorator is applied
- Verify schema has `validate=` parameters
- Check that location is set to `"query"`