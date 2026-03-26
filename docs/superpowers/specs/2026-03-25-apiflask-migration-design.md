# APIFlask Migration Design

**Date**: 2026-03-25
**Status**: Design Complete
**Goal**: Migrate from manual OpenAPI documentation to APIFlask for automatic spec generation and validation

## Overview

Migrate the Router Database API from manual OpenAPI spec maintenance to APIFlask framework, providing:
- Automatic OpenAPI spec generation from code
- Request/response validation
- Better developer experience with Swagger UI
- Reduced maintenance burden

## Architecture

### Current State
- Manual OpenAPI spec in `app/api/docs.py`
- Manual parameter parsing in each endpoint
- Response wrapper functions in `app/api/responses.py`
- Only 3 parameters documented (page, per_page, brand) while APIs use many more
- No response schema documentation

### Target State
- APIFlask framework with automatic OpenAPI generation
- Marshmallow schemas for all requests and responses
- Automatic validation with clear error messages
- Complete parameter and response documentation
- Cleaner API responses (no envelope wrapper)

## Key Design Decisions

### 1. Framework Choice: APIFlask
**Decision**: Use APIFlask over Flask-RESTX or Marshmallow+Apispec

**Rationale**:
- Modern, lightweight framework
- Can adopt incrementally
- Minimal boilerplate
- Built-in validation from type hints
- Active development and good documentation
- Appropriate for ~12 endpoints

### 2. Migration Strategy: Full Migration
**Decision**: Migrate all endpoints at once (not incremental)

**Rationale**:
- No external API consumers
- Only internal use
- Clean, consistent result immediately
- Easier to maintain one approach

### 3. Response Format: Direct Data Return
**Decision**: Return data directly without envelope wrapper

**Before**: `{"item": {...}}` or `{"items": [...], "meta": {...}}`
**After**: Direct data or `{"items": [...], "meta": {...}}` for lists

**Rationale**:
- More RESTful and conventional
- Simpler for API consumers
- No backward compatibility concerns
- Cleaner API design

### 4. Error Format: APIFlask Default
**Decision**: Use APIFlask's standard validation error format

**Format**:
```json
{
  "detail": {
    "location": "query",
    "messages": {
      "field_name": ["error message"]
    }
  }
}
```

**Status Codes**:
- 400: Bad Request (parameter type errors)
- 422: Unprocessable Entity (validation failures)
- 404: Not Found (resource not found)

**Rationale**:
- Standard APIFlask behavior
- Clear, detailed error messages
- Helps API consumers debug requests

### 5. Code Organization: Keep Files Separate
**Decision**: Maintain existing file structure (routers.py, brands.py, cpus.py, rankings.py, meta.py)

**Rationale**:
- Easier to maintain
- Familiar structure for team
- Clear separation of concerns
- Each domain in its own file

## Request Schemas

### Router Endpoints

**RouterListQuery** (`GET /api/routers`):
```python
class RouterListQuery(Schema):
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
```

**CPURankingsQuery** (`GET /api/cpus/rankings`):
```python
class CPURankingsQuery(Schema):
    # Pagination
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))

    # Filters
    score_type = fields.Str(
        load_default="multi",
        validate=validate.OneOf(["single", "multi"]),
        metadata={"description": "Benchmark score type"}
    )
```

**RouterRankingsQuery** (`GET /api/rankings/routers`):
```python
class RouterRankingsQuery(Schema):
    rank_type = fields.Str(load_default="overall")
    limit = fields.Int(
        load_default=50,
        validate=validate.Range(min=1, max=100),
        metadata={"description": "Number of results"}
    )
```

**BrandRoutersQuery** (`GET /api/brands/{slug}/routers`):
```python
class BrandRoutersQuery(Schema):
    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    page_size = fields.Int(load_default=20, validate=validate.Range(min=1, max=100))
    # Note: Also accepts 'per_page' as alias for backward compatibility
```

**RouterCompareQuery** (`GET /api/routers/compare`):
```python
class RouterCompareQuery(Schema):
    slugs = fields.Str(
        required=True,
        metadata={"description": "Comma-separated router slugs to compare"}
    )
```

**Note**: `GET /api/cpus/{slug}/routers` accepts no query parameters (schema not needed).

### Path Parameters

Path parameters handled automatically by APIFlask route definitions:
```python
@app.get("/api/routers/<string:slug>")
@app.output(RouterDetailResponse)
def get_router(slug):
    # slug automatically extracted and validated
```

## Response Schemas

### Router Schemas

**RouterListItem** (for list responses):
```python
class RouterListItem(Schema):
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
```

**RouterListResponse**:
```python
class RouterListResponse(Schema):
    items = fields.List(fields.Nested(RouterListItem))
    meta = fields.Nested(PaginationMeta)
```

**RouterDetailResponse**:
```python
class RouterDetailResponse(Schema):
    id = fields.Int()
    slug = fields.Str()
    display_name = fields.Str()
    brand = fields.Nested(BrandNested)
    cpu = fields.Nested(CPUNested, allow_none=True)
    hero = fields.Nested(HeroSection)
    overview = fields.Nested(OverviewSection)
    specs = fields.Nested(SpecsSection)
    compare_fields = fields.Nested(CompareFields)
```

### Supporting Schemas

**PaginationMeta**:
```python
class PaginationMeta(Schema):
    page = fields.Int()
    page_size = fields.Int()
    pages = fields.Int()  # Total number of pages
    total = fields.Int()  # Total number of items
    has_next = fields.Bool()
    has_prev = fields.Bool()
```

**Nested Schemas**:
```python
class BrandNested(Schema):
    id = fields.Int()
    slug = fields.Str()
    name = fields.Str()

class CPUNested(Schema):
    id = fields.Int()
    slug = fields.Str()
    model_name = fields.Str()

class PriceInfo(Schema):
    current = fields.Int(allow_none=True)
    original = fields.Int(allow_none=True)
    discount = fields.Int(allow_none=True)
    currency = fields.Str()

class Price(Schema):
    new = fields.Nested(PriceInfo, allow_none=True)
    used = fields.Nested(PriceInfo, allow_none=True)

class SummarySpecs(Schema):
    """Router summary specs for list view - derived from _serialize_spec_summary()"""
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
    """Router hero section for detail view - derived from serialize_router_detail()"""
    cover_image_url = fields.Str(allow_none=True)
    gallery = fields.List(fields.Str(), allow_none=True)
    hero_summary = fields.Str(allow_none=True)
    new_price_cny = fields.Float(allow_none=True)
    used_price_cny = fields.Float(allow_none=True)
    buy_url = fields.Str(allow_none=True)
    affiliate_url = fields.Str(allow_none=True)
    tags = fields.List(fields.Str(), allow_none=True)

class OverviewSection(Schema):
    """Router overview section for detail view - derived from serialize_router_detail()"""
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
    """Router full specs for detail view - derived from _serialize_spec_detail()"""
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
    """Router comparison fields - derived from _router_compare_fields()"""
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
```

## Endpoint Migration

### Migration Pattern

**Before (Flask)**:
```python
from flask import Blueprint, request, jsonify

routers_bp = Blueprint('routers', __name__)

@routers_bp.route('/api/routers', methods=['GET'])
def get_routers():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    brand = request.args.get('brand')
    # ... manual parameter parsing

    result = router_query_service.list_routers(
        page=page,
        page_size=page_size,
        brand=brand
    )
    return jsonify({"items": result.items, "meta": result.meta})
```

**After (APIFlask)**:
```python
from apiflask import APIFlask

@app.get('/api/routers')
@app.input(RouterListQuery, location='query')
@app.output(RouterListResponse)
def get_routers(query_data):
    # query_data already validated
    result = router_query_service.list_routers(**query_data)
    return result  # Auto-serialized
```

### Endpoints to Migrate

**Routers API** (`app/api/routers.py`):
- `GET /api/routers` - List with pagination and filters
- `GET /api/routers/<slug>` - Detail view
- `GET /api/routers/compare` - Comparison

**Brands API** (`app/api/brands.py`):
- `GET /api/brands` - List all brands
- `GET /api/brands/<slug>` - Brand detail
- `GET /api/brands/<slug>/routers` - Brand's routers with pagination

**CPUs API** (`app/api/cpus.py`):
- `GET /api/cpus` - List all CPUs
- `GET /api/cpus/rankings` - CPU rankings with score_type filter
- `GET /api/cpus/<slug>` - CPU detail
- `GET /api/cpus/<slug>/routers` - CPU's routers

**Rankings API** (`app/api/rankings.py`):
- `GET /api/rankings/routers` - Router rankings with type and limit

**Meta API** (`app/api/meta.py`):
- `GET /api/router-filters` - Filter metadata

## Application Configuration

### App Initialization

**Before**:
```python
from flask import Flask

def create_app():
    app = Flask(__name__)
    from app.api.routers import routers_bp
    app.register_blueprint(routers_bp)
    return app
```

**After**:
```python
from apiflask import APIFlask

def create_app():
    app = APIFlask(__name__)

    app.config['API_TITLE'] = 'Router Database API'
    app.config['API_VERSION'] = '1.0'
    app.config['OPENAPI_VERSION'] = '3.0.3'

    app.config['API_TAGS'] = [
        {'name': 'Routers', 'description': 'Router operations'},
        {'name': 'Brands', 'description': 'Brand operations'},
        {'name': 'CPUs', 'description': 'CPU operations'},
        {'name': 'Rankings', 'description': 'Ranking operations'},
        {'name': 'Meta', 'description': 'Metadata operations'},
    ]

    from app.api import routers, brands, cpus, rankings, meta

    return app
```

### OpenAPI Endpoints

Maintain same URLs (backward compatible):
- `GET /api/apidocs` - Swagger UI (auto-generated by APIFlask)
- `GET /api/openapi.json` - OpenAPI JSON spec (auto-generated by APIFlask)

## Testing Strategy

### Test Updates

**Validation Tests** (new):
```python
def test_invalid_page_parameter(client):
    response = client.get('/api/routers?page=-1')
    assert response.status_code == 422
    data = response.get_json()
    assert 'detail' in data
    assert 'page' in data['detail']['messages']

def test_invalid_price_range(client):
    response = client.get('/api/routers?price_min=-100')
    assert response.status_code == 422
```

**OpenAPI Spec Tests** (updated):
```python
def test_openapi_spec_endpoint(client):
    response = client.get('/api/openapi.json')
    assert response.status_code == 200
    spec = response.get_json()

    assert spec['openapi'] == '3.0.3'
    assert '/api/routers' in spec['paths']

    parameters = spec['paths']['/api/routers']['get']['parameters']
    param_names = [p['name'] for p in parameters]
    assert 'page' in param_names
    assert 'brand' in param_names
    assert 'price_min' in param_names
```

**Response Format Tests** (updated):
```python
def test_get_routers(client):
    response = client.get('/api/routers?page=1')
    assert response.status_code == 200
    data = response.get_json()

    # Direct list response or with items/meta
    assert 'items' in data or isinstance(data, list)
    if 'meta' in data:
        assert 'page' in data['meta']
        assert 'total' in data['meta']
```

## Implementation Plan

### Phase 1: Setup & Dependencies
1. Add `apiflask>=2.0.0` and `marshmallow>=3.0.0` to `requirements.txt`
2. Update `app/__init__.py` to use `APIFlask` instead of `Flask`
3. Create `app/api/schemas.py` with all request/response schemas

### Phase 2: Core Schemas
4. Define all query parameter schemas
5. Define all response schemas
6. Define nested schemas

### Phase 3: Migrate Endpoints (file by file)
7. Migrate `app/api/routers.py`
8. Migrate `app/api/brands.py`
9. Migrate `app/api/cpus.py`
10. Migrate `app/api/rankings.py`
11. Migrate `app/api/meta.py`

### Phase 4: Remove Legacy Code
12. Delete `app/api/docs.py`
13. Delete `app/api/responses.py`
14. Remove unused blueprint registrations

### Phase 5: Update Tests
15. Update `tests/test_api_docs.py`
16. Update all `tests/test_api_*.py` files
17. Add new validation tests
18. Add schema validation tests

### Phase 6: Documentation & Verification
19. Run all tests: `pytest tests/`
20. Verify Swagger UI at `/api/apidocs`
21. Verify OpenAPI JSON at `/api/openapi.json`
22. Test endpoints manually via Swagger UI
23. Update project documentation if needed

## File Changes

### Files to Create
- `app/api/schemas.py` - All Marshmallow schemas

### Files to Modify
- `requirements.txt` - Add dependencies
- `app/__init__.py` - Use APIFlask
- `app/api/routers.py` - Migrate to decorators
- `app/api/brands.py` - Migrate to decorators
- `app/api/cpus.py` - Migrate to decorators
- `app/api/rankings.py` - Migrate to decorators
- `app/api/meta.py` - Migrate to decorators
- `tests/test_api_docs.py` - Update tests
- `tests/test_api_routers.py` - Update tests
- `tests/test_api_brands.py` - Update tests
- `tests/test_api_cpus.py` - Update tests
- `tests/test_api_rankings.py` - Update tests

### Files to Delete
- `app/api/docs.py` - Manual OpenAPI builder
- `app/api/responses.py` - Response helpers

## Benefits

### Immediate Benefits
- ✅ All parameters automatically documented
- ✅ All response schemas automatically documented
- ✅ Automatic request validation
- ✅ Clear validation error messages
- ✅ Swagger UI with "Try it out" functionality

### Long-term Benefits
- ✅ No manual spec maintenance
- ✅ Documentation always in sync with implementation
- ✅ Type-safe parameter handling
- ✅ Reduced bugs from validation
- ✅ Better API consumer experience
- ✅ Easier onboarding for new developers

## Preserved Functionality

- ✅ All existing API endpoints and URL paths
- ✅ All query parameters (pagination, filters, etc.)
- ✅ Service layer logic (no changes needed)
- ✅ Swagger UI URL (`/api/apidocs`)
- ✅ OpenAPI JSON URL (`/api/openapi.json`)
- ✅ Existing test coverage

## Risk Mitigation

**Risk**: Breaking existing API consumers
**Mitigation**: No external consumers exist, only internal use. Safe to make breaking changes to response format.

**Risk**: Migration complexity
**Mitigation**: Clear implementation plan with phases. Test after each file migration.

**Risk**: Learning curve for APIFlask
**Mitigation**: Simple decorator-based API. Team can learn quickly from examples in codebase.

## Success Criteria

- [ ] All endpoints migrated to APIFlask decorators
- [ ] All request parameters documented in OpenAPI spec
- [ ] All response schemas documented in OpenAPI spec
- [ ] Automatic validation working for all parameters
- [ ] All tests passing (including new validation tests)
- [ ] Swagger UI functional at `/api/apidocs`
- [ ] OpenAPI JSON available at `/api/openapi.json`
- [ ] Manual OpenAPI builder (`docs.py`) removed
- [ ] Response helpers (`responses.py`) removed
- [ ] Code is cleaner and more maintainable