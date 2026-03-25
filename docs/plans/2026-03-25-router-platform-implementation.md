# Router Platform Refactor Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Rebuild the current backend into a lean fixed-field router catalog that supports router listing, detail, comparison, brand pages, CPU rankings, and offline CSV or JSON imports.

**Architecture:** Replace the current layered catalog/raw/editorial schema with a flattened formal catalog made of brands, CPUs, routers, router specs, router prices, and router highlights. Remove raw evidence-chain concepts from the core application, rebuild API serializers around page contracts, and add importer paths for standardized offline data files.

**Tech Stack:** Flask, Flask-SQLAlchemy, Alembic, pytest, SQLite for tests, offline Python import commands

---

### Task 1: Freeze current behavior with refactor-target tests

**Files:**
- Create: `tests/test_router_platform_models.py`
- Create: `tests/test_router_platform_imports.py`
- Create: `tests/test_api_router_filters.py`
- Modify: `tests/test_api_routers.py`
- Modify: `tests/test_api_compare.py`
- Modify: `tests/test_api_brands.py`
- Modify: `tests/test_api_cpus.py`

**Step 1: Write the failing tests**

Add tests that describe the target behavior:

- router list returns `price.new`, `price.used`, `tags`, and compact `summary_specs`
- router detail returns structured `hero`, `overview`, `specs`, `cpu`, and `compare_fields`
- comparison endpoint returns grouped rows instead of detail payloads
- brand detail is split between `/api/brands/<slug>` and `/api/brands/<slug>/routers`
- CPU rankings support `score_type=single` and `score_type=multi`
- importer tests expect validated JSON or CSV input for brands, CPUs, routers, prices, and highlights

Example detail assertion:

```python
def test_get_router_detail_returns_page_sections(client, seeded_router_platform_data):
    response = client.get("/api/routers/asus-rt-be88u")
    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["hero"]["new_price_cny"] == 1999
    assert data["cpu"]["single_core_score"] == 520
    assert data["compare_fields"]["ram_mb"] == 1024
```

**Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_api_routers.py tests/test_api_compare.py tests/test_api_brands.py tests/test_api_cpus.py tests/test_api_router_filters.py tests/test_router_platform_models.py tests/test_router_platform_imports.py -v
```

Expected:

- FAIL because the current serializers, routes, and import flows do not match the new contract

**Step 3: Write the minimal scaffolding needed for the tests to import**

If import errors prevent meaningful failures, add empty test fixtures or placeholder modules only where needed:

- `tests/conftest.py`
- optional empty command module placeholders under `app/commands/`

Do not implement production behavior yet.

**Step 4: Run tests again to verify meaningful failures**

Run the same pytest command and confirm failures are now about missing fields, missing routes, or wrong payload shape.

**Step 5: Commit**

```bash
git add tests/test_api_routers.py tests/test_api_compare.py tests/test_api_brands.py tests/test_api_cpus.py tests/test_api_router_filters.py tests/test_router_platform_models.py tests/test_router_platform_imports.py tests/conftest.py
git commit -m ":children_crossing: (define router platform api contracts)"
```

### Task 2: Flatten the formal model layer

**Files:**
- Create: `app/models/brand.py`
- Create: `app/models/cpu.py`
- Create: `app/models/router.py`
- Create: `app/models/router_spec.py`
- Create: `app/models/router_price.py`
- Create: `app/models/router_highlight.py`
- Modify: `app/models/__init__.py`
- Delete: `app/models/catalog/brand.py`
- Delete: `app/models/catalog/cpu_chip.py`
- Delete: `app/models/catalog/cpu_alias.py`
- Delete: `app/models/catalog/router_model.py`
- Delete: `app/models/catalog/router_spec.py`
- Delete: `app/models/catalog/router_series.py`
- Delete: `app/models/catalog/router_score.py`
- Delete: `app/models/catalog/router_source_link.py`
- Delete: `app/models/editorial/router_commerce_link.py`
- Delete: `app/models/editorial/router_editorial.py`
- Delete: `app/models/editorial/router_firmware_support.py`
- Delete: `app/models/raw/extracted_entity.py`
- Delete: `app/models/raw/extraction_run.py`
- Delete: `app/models/raw/field_evidence.py`
- Delete: `app/models/raw/raw_router_record.py`
- Delete: `app/models/raw/source_page.py`
- Delete: `app/models/raw/source_site.py`
- Delete: `app/models/catalog/__init__.py`
- Delete: `app/models/editorial/__init__.py`
- Delete: `app/models/raw/__init__.py`

**Step 1: Write the failing model test**

Add model tests that assert:

- `Brand` exposes intro fields
- `Cpu` exposes single-core and multi-core scores
- `Router` has one `RouterSpec`, many `RouterPrice`, and many `RouterHighlight`
- obsolete raw models are no longer imported from `app.models`

Example:

```python
def test_router_has_price_and_highlight_relationships():
    from app.models import Router, RouterPrice, RouterHighlight
    assert Router.prices.property.mapper.class_ is RouterPrice
    assert Router.highlights.property.mapper.class_ is RouterHighlight
```

**Step 2: Run the model test to verify it fails**

Run:

```bash
pytest tests/test_router_platform_models.py -v
```

Expected:

- FAIL because the flattened models do not exist yet

**Step 3: Write the minimal implementation**

Create the new model files with explicit fixed fields:

- `app/models/brand.py`
- `app/models/cpu.py`
- `app/models/router.py`
- `app/models/router_spec.py`
- `app/models/router_price.py`
- `app/models/router_highlight.py`

Update `app/models/__init__.py` to export only the new formal entities.

**Step 4: Run the model test to verify it passes**

Run:

```bash
pytest tests/test_router_platform_models.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/models/brand.py app/models/cpu.py app/models/router.py app/models/router_spec.py app/models/router_price.py app/models/router_highlight.py app/models/__init__.py tests/test_router_platform_models.py
git commit -m ":art: (flatten router platform models)"
```

### Task 3: Replace the schema and migration base

**Files:**
- Modify: `migrations/versions/dfe22c8453a1_init_schema.py`
- Modify: `tests/test_migrations.py`
- Modify: `tests/conftest.py`

**Step 1: Write the failing migration test**

Update migration tests to assert the new tables and the absence of raw tables:

- `brands`
- `cpus`
- `routers`
- `router_specs`
- `router_prices`
- `router_highlights`

And assert old tables such as `source_pages`, `field_evidence`, and `raw_router_records` no longer exist.

**Step 2: Run the migration test to verify it fails**

Run:

```bash
pytest tests/test_migrations.py -v
```

Expected:

- FAIL because the current migration still builds the old schema

**Step 3: Write the minimal implementation**

Rewrite `migrations/versions/dfe22c8453a1_init_schema.py` so the initial schema matches the new formal catalog exactly.

Also adjust `tests/conftest.py` setup if fixtures assume removed tables.

**Step 4: Run the migration test to verify it passes**

Run:

```bash
pytest tests/test_migrations.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add migrations/versions/dfe22c8453a1_init_schema.py tests/test_migrations.py tests/conftest.py
git commit -m ":fire: (remove raw schema from platform backend)"
```

### Task 4: Rebuild seed fixtures around the new catalog

**Files:**
- Modify: `tests/conftest.py`
- Modify: `app/seeds/demo_data.py`
- Modify: `tests/test_seed.py`

**Step 1: Write the failing seed test**

Update seed tests to expect:

- brands with intros
- CPUs with single and multi scores
- routers with specs, current new and used prices, and highlights

Example:

```python
def test_seed_demo_data_creates_current_prices_and_tags(app, cli_runner):
    result = cli_runner.invoke(args=["seed-demo"])
    assert result.exit_code == 0
    from app.models import RouterPrice, RouterHighlight
    assert RouterPrice.query.filter_by(is_current=True).count() >= 2
    assert RouterHighlight.query.count() >= 4
```

**Step 2: Run the seed test to verify it fails**

Run:

```bash
pytest tests/test_seed.py -v
```

Expected:

- FAIL because the old demo seed still populates removed models

**Step 3: Write the minimal implementation**

Refactor `app/seeds/demo_data.py` and `tests/conftest.py` sample data to use only the new entities and fields.

Make sure demo data covers:

- at least two brands
- at least two CPUs
- at least three routers
- current new and used prices
- multiple highlights

**Step 4: Run the seed test to verify it passes**

Run:

```bash
pytest tests/test_seed.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/seeds/demo_data.py tests/conftest.py tests/test_seed.py
git commit -m ":necktie: (rebuild router catalog seed data)"
```

### Task 5: Add offline import commands for normalized JSON or CSV

**Files:**
- Create: `app/services/importers/__init__.py`
- Create: `app/services/importers/catalog_importer.py`
- Create: `app/commands/import_catalog.py`
- Modify: `app/__init__.py`
- Modify: `tests/test_router_platform_imports.py`

**Step 1: Write the failing importer test**

Add tests for:

- loading brands, CPUs, routers, prices, and highlights from JSON fixtures
- rejecting missing required fields
- updating current prices correctly
- rejecting routers whose `brand_slug` or `cpu_slug` is unknown

Example:

```python
def test_import_catalog_upserts_router_prices(app, tmp_path):
    payload = {"routers": [...], "router_prices": [...]}
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    result = runner.invoke(args=["import-catalog", str(path)])
    assert result.exit_code == 0
```

**Step 2: Run the importer test to verify it fails**

Run:

```bash
pytest tests/test_router_platform_imports.py -v
```

Expected:

- FAIL because the import service and CLI command do not exist

**Step 3: Write the minimal implementation**

Implement:

- `app/services/importers/catalog_importer.py` for JSON or CSV validation and upsert behavior
- `app/commands/import_catalog.py` as the CLI entrypoint
- registration in `app/__init__.py`

Keep the importer strict:

- validate required fields
- validate foreign keys
- replace `is_current` prices per router and `price_type`
- generate or upsert highlights safely

**Step 4: Run the importer test to verify it passes**

Run:

```bash
pytest tests/test_router_platform_imports.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/services/importers/__init__.py app/services/importers/catalog_importer.py app/commands/import_catalog.py app/__init__.py tests/test_router_platform_imports.py
git commit -m ":sparkles: (add normalized catalog importer)"
```

### Task 6: Rebuild router list, detail, filter, and compare APIs

**Files:**
- Modify: `app/api/routers.py`
- Modify: `app/api/meta.py`
- Create: `app/services/query/router_filters_service.py`
- Modify: `app/services/query/router_query_service.py`
- Modify: `tests/test_api_routers.py`
- Modify: `tests/test_api_compare.py`
- Modify: `tests/test_api_router_filters.py`

**Step 1: Write the failing API tests**

Expand tests to assert:

- router list supports filter parameters and page-oriented card payloads
- `GET /api/router-filters` exposes shared filter metadata
- router detail exposes `hero`, `overview`, `specs`, `cpu`, and `compare_fields`
- compare endpoint returns grouped rows ordered by section

Example compare assertion:

```python
def test_compare_returns_grouped_fields(client, seeded_router_platform_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u,netgear-rs700s")
    data = response.get_json()["item"]
    assert data["groups"][0]["group"] == "price"
```

**Step 2: Run the router API tests to verify they fail**

Run:

```bash
pytest tests/test_api_routers.py tests/test_api_compare.py tests/test_api_router_filters.py -v
```

Expected:

- FAIL because the existing routes only expose old shapes and minimal filters

**Step 3: Write the minimal implementation**

Refactor:

- `app/services/query/router_query_service.py`
- `app/services/query/router_filters_service.py`
- `app/api/routers.py`
- `app/api/meta.py`

Implement:

- router card serializer
- router detail page serializer
- grouped comparison serializer
- shared filter metadata generation

**Step 4: Run the router API tests to verify they pass**

Run:

```bash
pytest tests/test_api_routers.py tests/test_api_compare.py tests/test_api_router_filters.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/api/routers.py app/api/meta.py app/services/query/router_query_service.py app/services/query/router_filters_service.py tests/test_api_routers.py tests/test_api_compare.py tests/test_api_router_filters.py
git commit -m ":children_crossing: (shape router pages for frontend rendering)"
```

### Task 7: Rebuild brand APIs around header plus paginated routers

**Files:**
- Modify: `app/api/brands.py`
- Modify: `app/services/query/router_query_service.py`
- Modify: `tests/test_api_brands.py`

**Step 1: Write the failing brand API tests**

Add assertions for:

- `/api/brands` returns brand cards with intros and counts
- `/api/brands/<slug>` returns brand header data
- `/api/brands/<slug>/routers` returns the same card structure as `/api/routers`

Example:

```python
def test_get_brand_routers_returns_router_cards(client, seeded_router_platform_data):
    response = client.get("/api/brands/asus/routers?page=1&page_size=20")
    data = response.get_json()
    assert data["items"][0]["price"]["new"] == 1999
```

**Step 2: Run the brand API test to verify it fails**

Run:

```bash
pytest tests/test_api_brands.py -v
```

Expected:

- FAIL because brand router listing route does not exist yet

**Step 3: Write the minimal implementation**

Update:

- `app/api/brands.py` to split brand header and brand router listing
- `app/services/query/router_query_service.py` to support brand-scoped list queries with shared card serialization

**Step 4: Run the brand API test to verify it passes**

Run:

```bash
pytest tests/test_api_brands.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/api/brands.py app/services/query/router_query_service.py tests/test_api_brands.py
git commit -m ":necktie: (split brand header and brand router listing)"
```

### Task 8: Rebuild CPU ranking, detail, and related-router APIs

**Files:**
- Modify: `app/api/cpus.py`
- Modify: `app/services/query/cpu_query_service.py`
- Modify: `tests/test_api_cpus.py`
- Modify: `tests/test_api_rankings.py`

**Step 1: Write the failing CPU tests**

Add assertions for:

- `/api/cpus/rankings?score_type=single`
- `/api/cpus/rankings?score_type=multi`
- CPU detail returns benchmark metadata and intro fields
- related routers return card payloads with current prices and tags

Example:

```python
def test_get_cpu_rankings_by_single_core(client, seeded_router_platform_data):
    response = client.get("/api/cpus/rankings?score_type=single")
    data = response.get_json()
    assert data["items"][0]["single_core_score"] >= data["items"][1]["single_core_score"]
```

**Step 2: Run the CPU tests to verify they fail**

Run:

```bash
pytest tests/test_api_cpus.py tests/test_api_rankings.py -v
```

Expected:

- FAIL because CPU rankings and serializers still use the older single-score model

**Step 3: Write the minimal implementation**

Refactor:

- `app/api/cpus.py`
- `app/services/query/cpu_query_service.py`

Support:

- score-type-specific ranking queries
- CPU detail serializer with intro fields and benchmark metadata
- related router card serializer reuse

**Step 4: Run the CPU tests to verify they pass**

Run:

```bash
pytest tests/test_api_cpus.py tests/test_api_rankings.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/api/cpus.py app/services/query/cpu_query_service.py tests/test_api_cpus.py tests/test_api_rankings.py
git commit -m ":sparkles: (add cpu ladder api support)"
```

### Task 9: Remove obsolete ingestion and normalize entrypoints

**Files:**
- Modify: `app/__init__.py`
- Delete: `app/api/ingestion.py`
- Delete: `app/commands/normalize_raw.py`
- Modify: `app/api/__init__.py`
- Modify: `README.md`
- Modify: `tests/test_api_docs.py`

**Step 1: Write the failing smoke test**

Update tests and docs expectations so:

- old ingestion endpoints are gone
- docs list the new import command and current API routes

Example:

```python
def test_openapi_does_not_expose_ingestion_endpoints(client):
    response = client.get("/api/openapi.json")
    assert "/api/ingestion/source-pages" not in response.get_json()["paths"]
```

**Step 2: Run the smoke and docs tests to verify they fail**

Run:

```bash
pytest tests/test_api_docs.py tests/test_app.py -v
```

Expected:

- FAIL because the app still registers the ingestion blueprint and raw normalize command

**Step 3: Write the minimal implementation**

Remove obsolete registrations from:

- `app/__init__.py`
- `app/api/__init__.py`

Delete the obsolete route and command modules and update `README.md` to describe the new offline import workflow.

**Step 4: Run the smoke and docs tests to verify they pass**

Run:

```bash
pytest tests/test_api_docs.py tests/test_app.py -v
```

Expected:

- PASS

**Step 5: Commit**

```bash
git add app/__init__.py app/api/__init__.py README.md tests/test_api_docs.py tests/test_app.py
git commit -m ":fire: (remove raw ingestion entrypoints)"
```

### Task 10: Run the full suite and clean up any regressions

**Files:**
- Modify: any files touched in Tasks 1 through 9 only if failures require it

**Step 1: Run the full suite**

Run:

```bash
pytest tests -q
```

Expected:

- all tests pass

**Step 2: Fix only real regressions**

If failures remain:

- fix the smallest production or test issue
- rerun only the failing test first
- rerun the full suite after each fix cluster

**Step 3: Verify app startup**

Run:

```bash
python run.py
```

Expected:

- app boots cleanly with the new routes and no import errors

**Step 4: Verify the main endpoints manually**

Check:

- `GET /api/health`
- `GET /api/routers`
- `GET /api/routers/<slug>`
- `GET /api/routers/compare`
- `GET /api/brands`
- `GET /api/brands/<slug>`
- `GET /api/brands/<slug>/routers`
- `GET /api/cpus/rankings?score_type=single`
- `GET /api/cpus/<slug>`
- `GET /api/cpus/<slug>/routers`

**Step 5: Commit**

```bash
git add -A
git commit -m ":bug: (stabilize router platform refactor)"
```

## Notes for Execution

- Do not preserve the raw evidence-chain architecture unless a later requirement explicitly restores it
- Keep the database fixed-field and lean
- Keep import validation strict
- Reuse router card serialization across home, brand router listing, and CPU-related router listing
- Keep comparison field order centralized in code so frontend rendering stays stable
