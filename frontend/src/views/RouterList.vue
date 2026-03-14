<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useFilterStore } from '@/stores/filter'
import { getRouters } from '@/api/routers'
import type { Router, SortOption, WifiGeneration, Flashable } from '@/api/types'

const router = useRouter()
const route = useRoute()
const filterStore = useFilterStore()

// Router list state
const routers = ref<Router[]>([])
const isLoading = ref(true)
const error = ref<string | null>(null)

// Pagination state
const currentPage = ref(1)
const perPage = ref(12)
const totalItems = ref(0)

// Sort options
const sortOptions: { value: SortOption; label: string }[] = [
  { value: 'cpu_score:desc', label: 'CPU 性能 (高到低)' },
  { value: 'cpu_score:asc', label: 'CPU 性能 (低到高)' },
  { value: 'signal_score:desc', label: 'WiFi 信号 (高到低)' },
  { value: 'signal_score:asc', label: 'WiFi 信号 (低到高)' },
  { value: 'price_cny:asc', label: '价格 (低到高)' },
  { value: 'price_cny:desc', label: '价格 (高到低)' },
  { value: 'updated_at:desc', label: '更新时间 (最新)' }
]
const currentSort = ref<SortOption>('cpu_score:desc')

// Mobile filter panel toggle
const showMobileFilters = ref(false)

// Computed
const totalPages = computed(() => Math.ceil(totalItems.value / perPage.value))

const pageNumbers = computed(() => {
  const pages: (number | string)[] = []
  const total = totalPages.value
  const current = currentPage.value

  if (total <= 7) {
    for (let i = 1; i <= total; i++) pages.push(i)
  } else {
    if (current <= 3) {
      pages.push(1, 2, 3, 4, '...', total)
    } else if (current >= total - 2) {
      pages.push(1, '...', total - 3, total - 2, total - 1, total)
    } else {
      pages.push(1, '...', current - 1, current, current + 1, '...', total)
    }
  }

  return pages
})

// Active filters count
const activeFiltersCount = computed(() => {
  let count = 0
  if (filterStore.filters.brand) count++
  if (filterStore.filters.wifi_generation) count++
  if (filterStore.filters.flashable) count++
  if (filterStore.filters.cpu_model) count++
  if (filterStore.filters.min_price !== null) count++
  if (filterStore.filters.max_price !== null) count++
  return count
})

// Fetch routers
async function fetchRouters() {
  isLoading.value = true
  error.value = null

  try {
    const params = {
      ...filterStore.getFilterParams(),
      sort: currentSort.value,
      page: currentPage.value,
      per_page: perPage.value
    }

    const response = await getRouters(params)
    routers.value = response.data
    totalItems.value = response.meta.total
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to load routers'
    console.error('Failed to fetch routers:', e)
  } finally {
    isLoading.value = false
  }
}

// Apply filter and reset to page 1
function applyFilter() {
  currentPage.value = 1
  fetchRouters()
  showMobileFilters.value = false
}

// Reset all filters
function resetFilters() {
  filterStore.resetFilters()
  currentPage.value = 1
  fetchRouters()
}

// Handle page change
function goToPage(page: number | string) {
  if (typeof page === 'number' && page !== currentPage.value) {
    currentPage.value = page
    fetchRouters()
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

// Handle sort change
function handleSortChange(event: Event) {
  const target = event.target as HTMLSelectElement
  currentSort.value = target.value as SortOption
  currentPage.value = 1
  fetchRouters()
}

// Format price
function formatPrice(price: number | null | undefined): string {
  if (price === null || price === undefined) return '暂无报价'
  return `¥${price}`
}

// Get score display
function getScoreDisplay(score: number | null | undefined): string {
  if (score === null || score === undefined) return 'N/A'
  return score.toFixed(1)
}

// Get WiFi badge color
function getWifiBadgeColor(wifi: string | null | undefined): string {
  switch (wifi) {
    case 'WiFi7': return 'bg-emerald-500'
    case 'WiFi6E': return 'bg-blue-500'
    case 'WiFi6': return 'bg-cyan-500'
    case 'WiFi5': return 'bg-slate-400'
    default: return 'bg-slate-400'
  }
}

// Navigate to router detail
function goToRouter(slug: string) {
  router.push({ name: 'router-detail', params: { slug } })
}

// Sync filters from URL query params
function syncFiltersFromUrl() {
  if (route.query.brand) filterStore.setFilter('brand', route.query.brand as string)
  if (route.query.wifi_generation) filterStore.setFilter('wifi_generation', route.query.wifi_generation as WifiGeneration)
  if (route.query.flashable) filterStore.setFilter('flashable', route.query.flashable as Flashable)
  if (route.query.cpu_model) filterStore.setFilter('cpu_model', route.query.cpu_model as string)
  if (route.query.min_price) filterStore.setFilter('min_price', parseInt(route.query.min_price as string))
  if (route.query.max_price) filterStore.setFilter('max_price', parseInt(route.query.max_price as string))
}

onMounted(async () => {
  await filterStore.loadFilterOptions()
  syncFiltersFromUrl()
  fetchRouters()
})

// Watch for route changes to re-fetch
watch(() => route.query, () => {
  syncFiltersFromUrl()
  fetchRouters()
}, { deep: true })
</script>

<template>
  <div class="min-h-screen">
    <!-- Header -->
    <header class="px-6 py-8 border-b border-[var(--border)]">
      <div class="max-w-7xl mx-auto">
        <h1 class="text-3xl md:text-4xl font-semibold text-[var(--text-h)] mb-2">
          路由器列表
        </h1>
        <p class="text-[var(--text)]">
          共 {{ totalItems }} 款路由器
          <span v-if="activeFiltersCount > 0" class="text-[var(--accent)]">
            (已筛选 {{ activeFiltersCount }} 项)
          </span>
        </p>
      </div>
    </header>

    <div class="max-w-7xl mx-auto px-6 py-8">
      <div class="flex flex-col lg:flex-row gap-8">
        <!-- Filter Panel (Sidebar) -->
        <aside class="lg:w-72 flex-shrink-0">
          <!-- Mobile Filter Toggle -->
          <div class="lg:hidden mb-4">
            <button
              @click="showMobileFilters = !showMobileFilters"
              class="w-full flex items-center justify-between px-4 py-3 bg-[var(--bg)] border border-[var(--border)] rounded-lg"
            >
              <span class="flex items-center gap-2 font-medium text-[var(--text-h)]">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                </svg>
                筛选条件
              </span>
              <span v-if="activeFiltersCount > 0" class="px-2 py-0.5 text-xs bg-[var(--accent)] text-white rounded-full">
                {{ activeFiltersCount }}
              </span>
            </button>
          </div>

          <!-- Filter Panel Content -->
          <div
            class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6"
            :class="{ 'hidden lg:block': !showMobileFilters }"
          >
            <div class="flex items-center justify-between mb-6">
              <h2 class="text-lg font-semibold text-[var(--text-h)]">筛选条件</h2>
              <button
                v-if="activeFiltersCount > 0"
                @click="resetFilters"
                class="text-sm text-[var(--accent)] hover:underline"
              >
                重置
              </button>
            </div>

            <!-- Brand Filter -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-[var(--text-h)] mb-2">品牌</label>
              <select
                :value="filterStore.filters.brand"
                @change="filterStore.setFilter('brand', ($event.target as HTMLSelectElement).value); applyFilter()"
                class="w-full px-3 py-2.5 bg-[var(--social-bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
              >
                <option value="">全部品牌</option>
                <option v-for="brand in filterStore.filterOptions.brands" :key="brand" :value="brand">
                  {{ brand }}
                </option>
              </select>
            </div>

            <!-- WiFi Generation Filter -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-[var(--text-h)] mb-2">WiFi 标准</label>
              <div class="grid grid-cols-2 gap-2">
                <button
                  v-for="wifi in filterStore.filterOptions.wifi_generations"
                  :key="wifi"
                  @click="filterStore.setFilter('wifi_generation', filterStore.filters.wifi_generation === wifi ? '' : wifi); applyFilter()"
                  class="px-3 py-2 text-sm border rounded-lg transition-all"
                  :class="filterStore.filters.wifi_generation === wifi
                    ? 'bg-[var(--accent)] text-white border-[var(--accent)]'
                    : 'bg-[var(--bg)] text-[var(--text)] border-[var(--border)] hover:border-[var(--accent)]'"
                >
                  {{ wifi }}
                </button>
              </div>
            </div>

            <!-- Flashable Filter -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-[var(--text-h)] mb-2">可刷机</label>
              <div class="flex gap-2">
                <button
                  v-for="flash in ['yes', 'no', 'unknown']"
                  :key="flash"
                  @click="filterStore.setFilter('flashable', filterStore.filters.flashable === flash ? '' : flash as any); applyFilter()"
                  class="flex-1 px-3 py-2 text-sm border rounded-lg transition-all"
                  :class="filterStore.filters.flashable === flash
                    ? 'bg-[var(--accent)] text-white border-[var(--accent)]'
                    : 'bg-[var(--bg)] text-[var(--text)] border-[var(--border)] hover:border-[var(--accent)]'"
                >
                  {{ flash === 'yes' ? '可刷' : flash === 'no' ? '不可刷' : '未知' }}
                </button>
              </div>
            </div>

            <!-- CPU Model Filter -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-[var(--text-h)] mb-2">CPU 型号</label>
              <select
                :value="filterStore.filters.cpu_model"
                @change="filterStore.setFilter('cpu_model', ($event.target as HTMLSelectElement).value); applyFilter()"
                class="w-full px-3 py-2.5 bg-[var(--social-bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
              >
                <option value="">全部 CPU</option>
                <option v-for="cpu in filterStore.filterOptions.cpu_models" :key="cpu" :value="cpu">
                  {{ cpu }}
                </option>
              </select>
            </div>

            <!-- Price Range Filter -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-[var(--text-h)] mb-2">价格区间</label>
              <div class="flex items-center gap-2">
                <input
                  type="number"
                  :value="filterStore.filters.min_price"
                  @change="filterStore.setFilter('min_price', ($event.target as HTMLInputElement).value ? parseInt(($event.target as HTMLInputElement).value) : null); applyFilter()"
                  placeholder="最低"
                  class="w-full px-3 py-2.5 bg-[var(--social-bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                />
                <span class="text-[var(--text)]">-</span>
                <input
                  type="number"
                  :value="filterStore.filters.max_price"
                  @change="filterStore.setFilter('max_price', ($event.target as HTMLInputElement).value ? parseInt(($event.target as HTMLInputElement).value) : null); applyFilter()"
                  placeholder="最高"
                  class="w-full px-3 py-2.5 bg-[var(--social-bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                />
              </div>
              <p class="text-xs text-[var(--text)] mt-1">单位: 人民币 (CNY)</p>
            </div>
          </div>
        </aside>

        <!-- Main Content -->
        <main class="flex-1 min-w-0">
          <!-- Sort & View Controls -->
          <div class="flex items-center justify-between mb-6">
            <div class="flex items-center gap-2">
              <label class="text-sm text-[var(--text)]">排序:</label>
              <select
                :value="currentSort"
                @change="handleSortChange"
                class="px-3 py-2 bg-[var(--bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
              >
                <option v-for="option in sortOptions" :key="option.value" :value="option.value">
                  {{ option.label }}
                </option>
              </select>
            </div>

            <!-- Per page selector -->
            <div class="flex items-center gap-2">
              <label class="text-sm text-[var(--text)]">每页:</label>
              <select
                :value="perPage"
                @change="perPage = parseInt(($event.target as HTMLSelectElement).value); currentPage = 1; fetchRouters()"
                class="px-3 py-2 bg-[var(--bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
              >
                <option :value="12">12</option>
                <option :value="24">24</option>
                <option :value="48">48</option>
              </select>
            </div>
          </div>

          <!-- Loading State -->
          <div v-if="isLoading" class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            <div
              v-for="i in perPage"
              :key="i"
              class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 animate-pulse"
            >
              <div class="h-4 bg-[var(--social-bg)] rounded w-1/3 mb-4"></div>
              <div class="h-6 bg-[var(--social-bg)] rounded w-2/3 mb-2"></div>
              <div class="h-4 bg-[var(--social-bg)] rounded w-1/4"></div>
            </div>
          </div>

          <!-- Error State -->
          <div v-else-if="error" class="text-center py-16">
            <div class="text-red-500 mb-4">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
            <p class="text-[var(--text)] mb-4">{{ error }}</p>
            <button
              @click="fetchRouters"
              class="px-6 py-2 bg-[var(--accent)] text-white rounded-lg hover:opacity-90 transition-opacity"
            >
              重试
            </button>
          </div>

          <!-- Empty State -->
          <div v-else-if="routers.length === 0" class="text-center py-16">
            <div class="text-[var(--text)] mb-4">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <p class="text-lg text-[var(--text-h)] mb-2">没有找到匹配的路由器</p>
            <p class="text-[var(--text)] mb-6">试试调整筛选条件或清除筛选</p>
            <button
              @click="resetFilters"
              class="px-6 py-2 border border-[var(--accent)] text-[var(--accent)] rounded-lg hover:bg-[var(--accent-bg)] transition-colors"
            >
              清除筛选
            </button>
          </div>

          <!-- Router Cards Grid -->
          <div v-else class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            <article
              v-for="router in routers"
              :key="router.id"
              @click="goToRouter(router.slug)"
              class="group bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 cursor-pointer hover:shadow-lg hover:border-[var(--accent-border)] transition-all duration-300"
            >
              <!-- Header -->
              <div class="flex items-center justify-between mb-4">
                <span
                  v-if="router.wifi_generation"
                  class="px-3 py-1 text-xs text-white rounded-full"
                  :class="getWifiBadgeColor(router.wifi_generation)"
                >
                  {{ router.wifi_generation }}
                </span>

                <span
                  v-if="router.flashable"
                  class="text-xs px-2 py-1 rounded"
                  :class="router.flashable === 'yes' ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400'"
                >
                  {{ router.flashable === 'yes' ? '可刷机' : router.flashable === 'no' ? '不可刷' : '未知' }}
                </span>
              </div>

              <!-- Brand & Model -->
              <div class="mb-2">
                <span class="text-sm font-medium text-[var(--accent)]">{{ router.brand }}</span>
                <h3 class="text-lg font-semibold text-[var(--text-h)] group-hover:text-[var(--accent)] transition-colors">
                  {{ router.model }}
                </h3>
              </div>

              <!-- Price -->
              <p class="text-2xl font-bold text-[var(--text-h)] mb-4">
                {{ formatPrice(router.price_cny) }}
              </p>

              <!-- Score Bars -->
              <div class="space-y-3">
                <div v-if="router.cpu_score" class="flex items-center gap-3">
                  <span class="text-xs text-[var(--text)] w-12 flex-shrink-0">CPU</span>
                  <div class="flex-1 h-2 bg-[var(--social-bg)] rounded-full overflow-hidden">
                    <div
                      class="h-full bg-gradient-to-r from-[var(--accent)] to-purple-400 rounded-full"
                      :style="{ width: `${Math.min((router.cpu_score / 100) * 100, 100)}%` }"
                    ></div>
                  </div>
                  <span class="text-xs font-mono text-[var(--text-h)] w-10 text-right">
                    {{ getScoreDisplay(router.cpu_score) }}
                  </span>
                </div>

                <div v-if="router.signal_score" class="flex items-center gap-3">
                  <span class="text-xs text-[var(--text)] w-12 flex-shrink-0">信号</span>
                  <div class="flex-1 h-2 bg-[var(--social-bg)] rounded-full overflow-hidden">
                    <div
                      class="h-full bg-gradient-to-r from-emerald-400 to-green-500 rounded-full"
                      :style="{ width: `${Math.min((router.signal_score / 100) * 100, 100)}%` }"
                    ></div>
                  </div>
                  <span class="text-xs font-mono text-[var(--text-h)] w-10 text-right">
                    {{ getScoreDisplay(router.signal_score) }}
                  </span>
                </div>
              </div>
            </article>
          </div>

          <!-- Pagination -->
          <div v-if="totalPages > 1" class="mt-12 flex justify-center">
            <nav class="flex items-center gap-1">
              <!-- Previous -->
              <button
                @click="goToPage(currentPage - 1)"
                :disabled="currentPage === 1"
                class="p-2 rounded-lg border border-[var(--border)] text-[var(--text)] hover:bg-[var(--social-bg)] disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
                </svg>
              </button>

              <!-- Page Numbers -->
              <template v-for="page in pageNumbers" :key="page">
                <button
                  v-if="typeof page === 'number'"
                  @click="goToPage(page)"
                  class="min-w-[40px] h-10 rounded-lg border transition-colors"
                  :class="page === currentPage
                    ? 'bg-[var(--accent)] text-white border-[var(--accent)]'
                    : 'border-[var(--border)] text-[var(--text-h)] hover:bg-[var(--social-bg)]'"
                >
                  {{ page }}
                </button>
                <span v-else class="px-2 text-[var(--text)]">{{ page }}</span>
              </template>

              <!-- Next -->
              <button
                @click="goToPage(currentPage + 1)"
                :disabled="currentPage === totalPages"
                class="p-2 rounded-lg border border-[var(--border)] text-[var(--text)] hover:bg-[var(--social-bg)] disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7" />
                </svg>
              </button>
            </nav>
          </div>
        </main>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>