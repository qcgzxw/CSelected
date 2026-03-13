/**
 * API Types for Hardware Ladder
 * Based on OpenAPI specification at docs/api-spec.yaml
 */

export type WifiGeneration = 'WiFi5' | 'WiFi6' | 'WiFi6E' | 'WiFi7';
export type Flashable = 'yes' | 'no' | 'unknown';
export type SortOption =
  | 'cpu_score:desc'
  | 'cpu_score:asc'
  | 'signal_score:desc'
  | 'signal_score:asc'
  | 'price_cny:desc'
  | 'price_cny:asc'
  | 'updated_at:desc';

export interface RouterSpecs {
  ram_mb?: number;
  flash_mb?: number;
  cpu_cores?: number;
  cpu_freq_ghz?: number;
  cpu_arch?: string;
  wan_ports?: number;
  lan_ports?: number;
  port_25g?: number;
  port_10g?: number;
  usb_ports?: number;
  [key: string]: unknown;
}

export interface RouterFeatures {
  mesh?: boolean;
  bands?: string[];
  mimo_24?: string;
  mimo_5?: string;
  mimo_6?: string;
  antenna_count?: number;
  [key: string]: unknown;
}

export interface RouterContent {
  pros?: string[];
  cons?: string[];
  fit_for?: string[];
  not_fit_for?: string[];
  recommendation?: string;
  risk_notes?: string[];
  [key: string]: unknown;
}

export interface RouterCommerce {
  jd_url?: string | null;
  affiliate_url?: string | null;
  price_range?: string | null;
}

export interface RouterSources {
  official?: string[];
  jd?: string[];
  forums?: string[];
  reviews?: string[];
  [key: string]: unknown;
}

export interface Router {
  id: number;
  slug: string;
  brand: string;
  model: string;
  series?: string | null;
  price_cny?: number | null;
  wifi_generation?: WifiGeneration | null;
  cpu_model?: string | null;
  flashable?: Flashable | null;
  cpu_score?: number | null;
  signal_score?: number | null;
  specs?: RouterSpecs;
  features?: RouterFeatures;
  content?: RouterContent;
  commerce?: RouterCommerce;
  sources?: RouterSources;
  updated_at?: string | null;
}

export interface PaginationMeta {
  total: number;
  page: number;
  per_page: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  meta: PaginationMeta;
}

export interface RouterListResponse extends PaginatedResponse<Router> {}

export interface RouterDetailResponse {
  data: Router;
  meta: PaginationMeta;
}

export interface RankingResponse extends PaginatedResponse<Router> {}

export interface CompareData {
  routers: Router[];
  conclusion: string;
}

export interface CompareResponse {
  data: CompareData;
  meta: PaginationMeta;
}

export interface PriceRange {
  min: number;
  max: number;
}

export interface FilterOptions {
  brands: string[];
  cpu_models: string[];
  wifi_generations: WifiGeneration[];
  flashable_options: Flashable[];
  price_range: PriceRange;
}

export interface FilterOptionsResponse {
  data: FilterOptions;
  meta: PaginationMeta;
}

export interface ErrorInfo {
  code: string;
  message: string;
}

export interface ErrorResponse {
  error: ErrorInfo;
}

export interface ApiError extends Error {
  code?: string;
  response?: {
    data: ErrorResponse;
  };
}