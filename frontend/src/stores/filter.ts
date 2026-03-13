/**
 * Filter Store
 * Manages filter state and filter options for router selection
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getFilterOptions } from '@/api/routers'
import type { FilterOptions, Flashable, WifiGeneration } from '@/api/types'

export const useFilterStore = defineStore('filter', () => {
  // Filter state - current filter values
  const filters = ref({
    brand: '',
    wifi_generation: '' as WifiGeneration | '',
    flashable: '' as Flashable | '',
    cpu_model: '',
    min_price: null as number | null,
    max_price: null as number | null
  })

  // Filter options loaded from API
  const filterOptions = ref<FilterOptions>({
    brands: [],
    cpu_models: [],
    wifi_generations: ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
    flashable_options: ['yes', 'no', 'unknown'],
    price_range: { min: 0, max: 0 }
  })

  // Loading state
  const isLoading = ref(false)

  // Error state
  const error = ref<string | null>(null)

  /**
   * Load filter options from API
   */
  async function loadFilterOptions() {
    isLoading.value = true
    error.value = null

    try {
      const response = await getFilterOptions()
      filterOptions.value = response.data

      // If price range is not provided by API, set reasonable defaults
      if (!filterOptions.value.price_range || filterOptions.value.price_range.max === 0) {
        filterOptions.value.price_range = { min: 0, max: 5000 }
      }
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to load filter options'
      console.error('Failed to load filter options:', e)

      // Set fallback defaults on error
      filterOptions.value = {
        brands: [],
        cpu_models: [],
        wifi_generations: ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
        flashable_options: ['yes', 'no', 'unknown'],
        price_range: { min: 0, max: 5000 }
      }
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Reset all filters to default values
   */
  function resetFilters() {
    filters.value = {
      brand: '',
      wifi_generation: '',
      flashable: '',
      cpu_model: '',
      min_price: null,
      max_price: null
    }
  }

  /**
   * Set a single filter value
   */
  function setFilter<K extends keyof typeof filters.value>(key: K, value: (typeof filters.value)[K]) {
    filters.value[key] = value
  }

  /**
   * Check if any filter is active
   */
  function hasActiveFilters(): boolean {
    return !!(
      filters.value.brand ||
      filters.value.wifi_generation ||
      filters.value.flashable ||
      filters.value.cpu_model ||
      filters.value.min_price !== null ||
      filters.value.max_price !== null
    )
  }

  /**
   * Get filters as query params object (for API calls)
   */
  function getFilterParams() {
    const params: Record<string, string | number | undefined> = {}

    if (filters.value.brand) params.brand = filters.value.brand
    if (filters.value.wifi_generation) params.wifi_generation = filters.value.wifi_generation
    if (filters.value.flashable) params.flashable = filters.value.flashable
    if (filters.value.cpu_model) params.cpu_model = filters.value.cpu_model
    if (filters.value.min_price !== null) params.min_price = filters.value.min_price
    if (filters.value.max_price !== null) params.max_price = filters.value.max_price

    return params
  }

  return {
    filters,
    filterOptions,
    isLoading,
    error,
    loadFilterOptions,
    resetFilters,
    setFilter,
    hasActiveFilters,
    getFilterParams
  }
})