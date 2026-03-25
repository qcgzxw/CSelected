# Router Selection Platform Design

## Goal

Build a backend for a router comparison and selection platform whose core value is accurate, structured, fixed-field hardware data. The platform is a parameter tool, not a content-led recommendation site. Users should be able to browse, filter, compare, and inspect router models using detailed and trustworthy specifications, then decide for themselves.

The database should remain lean and stable. Raw crawling, article collection, LLM extraction, and multi-article consolidation happen outside the application. The application only ingests validated, normalized CSV or JSON files with fixed fields.

## Product Scope

The platform backend must support:

- Home page router listing with pagination and ordered sorting
- Filters for price, brand, network interfaces, WiFi generation, and other important hardware capabilities
- Router cards with image, name, new and used reference prices, JD purchase link and affiliate link, and feature tags
- Router detail page with complete structured specifications
- Router comparison page with horizontally aligned core parameters
- Brand listing page with logo, name, and router counts
- Brand detail page with brand introduction and brand-specific router listing with filters
- CPU ranking page sorted by benchmark scores, including CPU metadata and related routers

## Design Principles

- Fixed schema first: the database stores final normalized fields only
- No raw data warehouse in production: source pages, extraction runs, evidence chains, and arbitrary raw blobs are outside the formal product design
- API responses are page-oriented: each page gets a response shape optimized for rendering
- Query stability over flexibility: filters and comparison fields are explicit, not ad hoc
- Offline normalization pipeline: crawler and LLM processing adapt to the schema, not the other way around

## Recommended Architecture

The recommended architecture has three layers.

### 1. Standardized File Layer

Offline scripts collect and merge official pages, teardown posts, review sites, and commerce data. LLM processing consolidates all known information for a router model or CPU into fixed-field CSV or JSON files.

Suggested standardized files:

- `brands.json` or `brands.csv`
- `cpus.json` or `cpus.csv`
- `routers.json` or `routers.csv`
- `router_prices.json` or `router_prices.csv`
- optional `router_highlights.json` or `router_highlights.csv`

### 2. Catalog Database Layer

The application database stores only the normalized entities that power the product. There is no dependency on raw page snapshots or extraction evidence.

### 3. API Aggregation Layer

The API assembles page-specific views for:

- home listing
- router detail
- router comparison
- brand list
- brand detail
- CPU rankings
- CPU detail and related routers

## Data Model

The current multi-layer model organization should be simplified. Formal product models should live directly under `app/models/` and focus on the final catalog.

### Keep as first-class entities

- `brand`
- `cpu`
- `router`
- `router_spec`
- `router_price`
- `router_highlight`

### Remove from the formal product design

These models are not aligned with the fixed-field catalog direction and should be removed or at least taken out of the main architecture:

- `ExtractedEntity`
- `ExtractionRun`
- `FieldEvidence`
- `RawRouterRecord`
- `SourcePage`
- `SourceSite`
- related `raw_*`, `field_*`, `source_*` concepts

### Optional supporting entity

- `router_article_ref`
  - only if the product wants to retain a small number of human-readable reference links
  - should stay minimal and must not reintroduce a raw-data subsystem

## Table Design

### `brands`

Purpose:
Store brand identity and the descriptive content required for brand pages.

Required fields:

- `id`
- `slug`
- `name_cn`
- `name_en`
- `display_name`
- `logo_url`
- `official_site`
- `country_code`
- `founded_year`
- `brand_tier`
- `intro_short`
- `intro_full`
- `sort_order`
- `is_active`
- `created_at`
- `updated_at`

### `cpus`

Purpose:
Store CPU metadata and the benchmark values required for the CPU ranking page.

Required fields:

- `id`
- `slug`
- `vendor`
- `model_name`
- `display_name`
- `architecture`
- `core_count`
- `thread_count`
- `base_freq_ghz`
- `boost_freq_ghz`
- `process_nm`
- `launch_date`
- `single_core_score`
- `multi_core_score`
- `score_source`
- `score_date`
- `intro_short`
- `intro_full`
- `is_active`
- `created_at`
- `updated_at`

Notes:

- A single cached CPU score is not enough for the target product
- CPU rankings must distinguish single-core and multi-core scores

### `routers`

Purpose:
Store router identity, presentation fields, lifecycle state, and lightweight summary attributes.

Required fields:

- `id`
- `slug`
- `brand_id`
- `cpu_id`
- `model_name`
- `display_name`
- `normalized_model`
- `series_name`
- `product_type`
- `positioning`
- `market_status`
- `release_date`
- `eol_date`
- `cover_image_url`
- `gallery_json`
- `is_recommended`
- `is_featured`
- `is_active`
- `sort_order`
- `created_at`
- `updated_at`

Notes:

- `series_name` should remain a simple field unless a true series feature is required later
- prices should not be embedded here as the primary source of truth

### `router_specs`

Purpose:
Store the full fixed-field specification set for filtering, comparison, and detail presentation.

Required fields:

- `id`
- `router_id`
- `wifi_generation`
- `wireless_be`
- `band_count`
- `supports_24ghz`
- `supports_5ghz`
- `supports_6ghz`
- `supports_mlo`
- `supports_320mhz`
- `rate_24_mbps`
- `rate_5_mbps`
- `rate_6_mbps`
- `cpu_model_text`
- `cpu_cores`
- `cpu_threads`
- `cpu_freq_ghz`
- `ram_mb`
- `flash_mb`
- `storage_mb`
- `wan_ports`
- `lan_ports`
- `wan_lan_combo_ports`
- `port_1g_count`
- `port_2_5g_count`
- `port_5g_count`
- `port_10g_count`
- `usb_ports`
- `usb_2_count`
- `usb_3_count`
- `antenna_count`
- `antenna_type`
- `max_theoretical_devices`
- `recommended_area_m2_min`
- `recommended_area_m2_max`
- `mesh_support`
- `ipv6_support`
- `link_aggregation_support`
- `dual_wan_support`
- `vpn_support`
- `adblock_support`
- `parental_control_support`
- `app_control_support`
- `flashable_status`
- `created_at`
- `updated_at`

Notes:

- This table is the core of the platform
- Comparison fields and filters should come from this schema, not from arbitrary JSON

### `router_prices`

Purpose:
Store price history while allowing the API to expose current prices efficiently.

Required fields:

- `id`
- `router_id`
- `price_type`
- `merchant`
- `channel`
- `product_url`
- `affiliate_url`
- `price_cny`
- `captured_at`
- `is_current`
- `created_at`
- `updated_at`

Rules:

- support at least `new` and `used` price types
- current price APIs read from rows where `is_current = true`
- historical rows remain available for future price trend features

### `router_highlights`

Purpose:
Store stable feature tags for list cards, brand pages, and detail hero areas.

Required fields:

- `id`
- `router_id`
- `key`
- `label`
- `sort_order`
- `created_at`
- `updated_at`

Notes:

- highlights can be generated by offline scripts from fixed specifications
- manual overrides are allowed if needed

## API Contract

The backend should not mirror database tables directly. Each page should receive a rendering-friendly response.

### `GET /api/routers`

Purpose:
Home page listing and reusable listing for brand pages.

Query parameters:

- `page`
- `page_size`
- `sort`
- `price_min`
- `price_max`
- `brand`
- `wifi_gen`
- `band_count`
- `has_2_5g`
- `has_10g`
- `mesh`
- `usb`
- `flashable`
- `cpu_slug`
- `highlights`

Response shape:

- `items`
  - router card view with name, brand, image, current new and used prices, purchase links, tags, and compact summary specs
- `meta`
  - pagination metadata

### `GET /api/router-filters`

Purpose:
Return filter metadata shared by the home page and brand detail page.

Should include:

- brand options with counts
- available WiFi generations
- price buckets or bounds
- interface capability options
- common highlights

### `GET /api/routers/{slug}`

Purpose:
Return a full router detail view.

Suggested response sections:

- `brand`
- `hero`
- `overview`
- `specs`
- `cpu`
- `compare_fields`

Notes:

- detail output should be structured, not a flat blob
- the same page should expose enough data for a future high-quality frontend template

### `GET /api/routers/compare`

Purpose:
Return a comparison-oriented shape rather than an array of detail pages.

Query parameter:

- `slugs`

Suggested response sections:

- `routers`
  - identities of selected routers
- `groups`
  - ordered field groups such as price, wireless, hardware, interfaces, and features

Each group contains:

- `field`
- `label`
- `values`

Notes:

- this endpoint should define the canonical comparison order
- frontend rendering should be straightforward and consistent

### `GET /api/brands`

Purpose:
Return the brand directory view.

Response should include:

- brand identity fields
- logo
- router count
- sort metadata

### `GET /api/brands/{slug}`

Purpose:
Return brand detail header data.

Response should include:

- identity fields
- short and long introductions
- logo
- official site
- aggregate counts if useful

### `GET /api/brands/{slug}/routers`

Purpose:
Return the paginated router listing for a single brand using the same card structure as `GET /api/routers`.

Notes:

- keeps brand header and brand listing concerns cleanly separated
- supports filtering and pagination cleanly

### `GET /api/cpus/rankings`

Purpose:
Support the CPU ladder page.

Query parameters:

- `score_type=single|multi`
- pagination if needed

Response should include:

- CPU identity
- benchmark scores
- intro snippet
- core metadata

### `GET /api/cpus/{slug}`

Purpose:
Return CPU detail data.

Should include:

- metadata
- single-core and multi-core scores
- intro text
- source metadata for scores

### `GET /api/cpus/{slug}/routers`

Purpose:
Return router cards for routers using the selected CPU.

## Data Flow

The intended ingestion workflow is offline-first.

1. Crawl or collect official pages, forums, teardown posts, review pages, and commerce sources
2. Consolidate all data for a router model or CPU outside the application
3. Use LLM processing to normalize those inputs into a fixed schema
4. Export standardized CSV or JSON files
5. Run Python import scripts that validate and upsert formal database records
6. Serve all product pages from the normalized database only

Import scripts should handle:

- schema validation
- required field checks
- duplicate slug detection
- foreign key validation
- current price switching
- highlight generation
- safe updates of existing records

## Query and Presentation Rules

- Home and brand listings share the same router card contract
- Comparison uses a dedicated grouped comparison contract
- CPU rankings are explicitly split by single-core and multi-core scores
- Tags shown on router cards should come from `router_highlights`, not from frontend heuristics
- Current new and used prices should be resolved from `router_prices`

## Project Restructure Recommendation

The project is early enough that a broad cleanup is justified.

Recommended structural changes:

- flatten model organization under `app/models/`
- remove the current `catalog`, `raw`, and `editorial` layering
- replace experimental or overbuilt raw-data entities with a lean formal catalog
- rewrite serializers around page contracts instead of direct model mirroring
- rebuild query services around filterable list, detail, compare, brand, and CPU ranking needs

Suggested target model files:

- `app/models/brand.py`
- `app/models/cpu.py`
- `app/models/router.py`
- `app/models/router_spec.py`
- `app/models/router_price.py`
- `app/models/router_highlight.py`

## Migration Strategy

The target architecture is different enough from the current design that a clean rebuild is acceptable.

Recommended direction:

- remove unused raw-data models and routes
- redefine the formal schema around the new entities
- update seed data to match the new model
- rewrite API tests to match the page-oriented response contracts
- add importer tests around CSV or JSON ingestion

## Testing Strategy

The implementation should be validated by:

- model tests for uniqueness, relationships, and required fields
- import tests for CSV or JSON normalization and upsert behavior
- API tests for list filters, comparison output, brand detail, and CPU rankings
- end-to-end seed tests ensuring realistic router, CPU, price, and tag data render correctly through the API

## Final Recommendation

Treat this project as a fresh structured catalog backend rather than as an extension of the current experimental schema. The most maintainable direction is:

- lean fixed-field database
- offline LLM normalization into CSV or JSON
- page-specific API contracts
- dedicated price history and stable highlights
- removal of evidence-chain and raw-page concepts from the formal product architecture
