/**
 * Router API Functions
 * All endpoints from /routers, /rankings, /compare, and /meta
 */

import client from './client';
import type {
  RouterListResponse,
  RouterDetailResponse,
  RankingResponse,
  CompareResponse,
  FilterOptionsResponse,
  Router,
  Flashable,
  WifiGeneration,
  SortOption,
} from './types';

/**
 * Query parameters for router list
 */
export interface GetRoutersParams {
  brand?: string;
  wifi_generation?: WifiGeneration;
  flashable?: Flashable;
  cpu_model?: string;
  min_price?: number;
  max_price?: number;
  sort?: SortOption;
  page?: number;
  per_page?: number;
}

/**
 * Query parameters for ranking endpoints
 */
export interface GetRankingParams {
  limit?: number;
}

/**
 * Get router list with optional filters and pagination
 */
export async function getRouters(params?: GetRoutersParams): Promise<RouterListResponse> {
  const response = await client.get<RouterListResponse>('/routers', { params });
  return response.data;
}

/**
 * Get router detail by slug
 */
export async function getRouterDetail(slug: string): Promise<RouterDetailResponse> {
  const response = await client.get<RouterDetailResponse>(`/routers/${slug}`);
  return response.data;
}

/**
 * Get general ranking (combined score)
 */
export async function getGeneralRanking(params?: GetRankingParams): Promise<RankingResponse> {
  const response = await client.get<RankingResponse>('/rankings/general', { params });
  return response.data;
}

/**
 * Get CPU performance ranking
 */
export async function getCPURanking(params?: GetRankingParams): Promise<RankingResponse> {
  const response = await client.get<RankingResponse>('/rankings/cpu', { params });
  return response.data;
}

/**
 * Get WiFi signal ranking
 */
export async function getSignalRanking(params?: GetRankingParams): Promise<RankingResponse> {
  const response = await client.get<RankingResponse>('/rankings/signal', { params });
  return response.data;
}

/**
 * Compare routers by slugs (2-3 routers)
 * @param slugs - Array of router slugs
 */
export async function compareRouters(slugs: string[]): Promise<CompareResponse> {
  const response = await client.get<CompareResponse>('/compare', {
    params: { slugs: slugs.join(',') },
  });
  return response.data;
}

/**
 * Get filter options (brands, CPU models, WiFi generations, etc.)
 */
export async function getFilterOptions(): Promise<FilterOptionsResponse> {
  const response = await client.get<FilterOptionsResponse>('/meta/filters');
  return response.data;
}

export default {
  getRouters,
  getRouterDetail,
  getGeneralRanking,
  getCPURanking,
  getSignalRanking,
  compareRouters,
  getFilterOptions,
};