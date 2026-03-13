<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getGeneralRanking, getFilterOptions } from '@/api/routers'
import type { Router, FilterOptions } from '@/api/types'

const router = useRouter()

// Featured routers
const featuredRouters = ref<Router[]>([])
const isLoadingRouters = ref(true)
const routerError = ref<string | null>(null)

// Filter options
const filterOptions = ref<FilterOptions>({
  brands: [],
  cpu_models: [],
  wifi_generations: ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
  flashable_options: ['yes', 'no', 'unknown'],
  price_range: { min: 0, max: 5000 }
})
const isLoadingFilters = ref(true)

// Quick filter tags
const quickFilters = ref([
  { label: 'WiFi7', value: 'WiFi7', type: 'wifi_generation' },
  { label: 'WiFi6E', value: 'WiFi6E', type: 'wifi_generation' },
  { label: 'WiFi6', value: 'WiFi6', type: 'wifi_generation' },
  { label: '可刷机', value: 'yes', type: 'flashable' },
  { label: '预算内', value: '500', type: 'max_price' }
])

// Fetch featured routers (general ranking, top 6)
async function fetchFeaturedRouters() {
  isLoadingRouters.value = true
  routerError.value = null

  try {
    const response = await getGeneralRanking({ limit: 6 })
    featuredRouters.value = response.data
  } catch (e) {
    routerError.value = e instanceof Error ? e.message : 'Failed to load routers'
    console.error('Failed to fetch featured routers:', e)
  } finally {
    isLoadingRouters.value = false
  }
}

// Fetch filter options
async function fetchFilterOptions() {
  isLoadingFilters.value = true

  try {
    const response = await getFilterOptions()
    filterOptions.value = response.data
  } catch (e) {
    console.error('Failed to fetch filter options:', e)
  } finally {
    isLoadingFilters.value = false
  }
}

// Navigate to router detail
function goToRouter(slug: string) {
  router.push({ name: 'router-detail', params: { slug } })
}

// Navigate to router list with filter
function applyQuickFilter(filter: { value: string; type: string }) {
  const query: Record<string, string> = {}

  if (filter.type === 'wifi_generation') {
    query.wifi_generation = filter.value
  } else if (filter.type === 'flashable') {
    query.flashable = filter.value
  } else if (filter.type === 'max_price') {
    query.max_price = filter.value
  }

  router.push({ name: 'router-list', query })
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

// Get WiFi generation badge color
function getWifiBadgeColor(wifi: string | null | undefined): string {
  switch (wifi) {
    case 'WiFi7': return 'bg-emerald-500'
    case 'WiFi6E': return 'bg-blue-500'
    case 'WiFi6': return 'bg-cyan-500'
    case 'WiFi5': return 'bg-slate-400'
    default: return 'bg-slate-400'
  }
}

onMounted(() => {
  fetchFeaturedRouters()
  fetchFilterOptions()
})
</script>

<template>
  <div class="min-h-screen">
    <!-- Hero Section -->
    <section class="relative py-20 md:py-32 px-6 overflow-hidden">
      <!-- Background Pattern -->
      <div class="absolute inset-0 opacity-30">
        <div class="absolute top-0 right-0 w-96 h-96 bg-[var(--accent)] rounded-full blur-[150px] translate-x-1/2 -translate-y-1/2"></div>
        <div class="absolute bottom-0 left-0 w-64 h-64 bg-[var(--accent)] rounded-full blur-[120px] -translate-x-1/2 translate-y-1/2 opacity-50"></div>
      </div>

      <div class="relative max-w-7xl mx-auto">
        <div class="max-w-3xl">
          <!-- Badge -->
          <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[var(--accent-bg)] border border-[var(--accent-border)] text-[var(--accent)] text-sm font-medium mb-6">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            路由器选购指南
          </div>

          <!-- Headline -->
          <h1 class="text-4xl md:text-6xl font-semibold tracking-tight text-[var(--text-h)] leading-tight mb-6">
            找到最适合你的
            <span class="text-[var(--accent)]">路由器</span>
          </h1>

          <!-- Subheadline -->
          <p class="text-lg md:text-xl text-[var(--text)] max-w-2xl mb-8 leading-relaxed">
            专业的路由器性能对比榜单，基于 CPU 算力、WiFi 信号、性价比等多维度数据，
            帮助你做出明智的购买决策。
          </p>

          <!-- Quick Actions -->
          <div class="flex flex-wrap gap-4">
            <router-link
              to="/routers/cpu"
              class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--text-h)] text-[var(--bg)] rounded-lg font-medium hover:opacity-90 transition-opacity"
            >
              <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
              </svg>
              CPU 性能榜
            </router-link>

            <router-link
              to="/routers/signal"
              class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--bg)] text-[var(--text-h)] border border-[var(--border)] rounded-lg font-medium hover:bg-[var(--social-bg)] transition-colors"
            >
              <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M8.111 16.404a5.5 5.5 0 017.778 0M12 20h.01m-7.08-7.071c3.904-3.905 10.236-3.905 14.141 0M1.394 9.393c5.857-5.857 15.355-5.857 21.213 0" />
              </svg>
              WiFi 信号榜
            </router-link>

            <router-link
              to="/routers"
              class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--bg)] text-[var(--text-h)] border border-[var(--border)] rounded-lg font-medium hover:bg-[var(--social-bg)] transition-colors"
            >
              <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 10h16M4 14h16M4 18h16" />
              </svg>
              全部路由器
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick Filter Tags -->
    <section class="px-6 py-8 border-t border-b border-[var(--border)]">
      <div class="max-w-7xl mx-auto">
        <div class="flex items-center gap-4 flex-wrap">
          <span class="text-sm font-medium text-[var(--text)]">快速筛选:</span>

          <button
            v-for="filter in quickFilters"
            :key="filter.value + filter.type"
            @click="applyQuickFilter(filter)"
            class="px-4 py-2 text-sm bg-[var(--social-bg)] text-[var(--text-h)] rounded-full hover:bg-[var(--accent-bg)] hover:text-[var(--accent)] hover:border-[var(--accent-border)] border border-transparent transition-all"
          >
            {{ filter.label }}
          </button>

          <span v-if="!isLoadingFilters" class="text-xs text-[var(--text)] ml-auto">
            {{ filterOptions.brands.length }} 个品牌, {{ filterOptions.wifi_generations.length }} 种 WiFi 标准
          </span>
        </div>
      </div>
    </section>

    <!-- Featured Routers -->
    <section class="px-6 py-16">
      <div class="max-w-7xl mx-auto">
        <!-- Section Header -->
        <div class="flex items-center justify-between mb-10">
          <div>
            <h2 class="text-2xl md:text-3xl font-semibold text-[var(--text-h)] mb-2">
              推荐路由器
            </h2>
            <p class="text-[var(--text)]">综合性能排名 TOP 6</p>
          </div>

          <router-link
            to="/routers"
            class="inline-flex items-center gap-2 text-[var(--accent)] hover:opacity-80 transition-opacity"
          >
            查看全部
            <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7" />
            </svg>
          </router-link>
        </div>

        <!-- Loading State -->
        <div v-if="isLoadingRouters" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div
            v-for="i in 6"
            :key="i"
            class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 animate-pulse"
          >
            <div class="h-4 bg-[var(--social-bg)] rounded w-1/3 mb-4"></div>
            <div class="h-6 bg-[var(--social-bg)] rounded w-2/3 mb-2"></div>
            <div class="h-4 bg-[var(--social-bg)] rounded w-1/4"></div>
          </div>
        </div>

        <!-- Error State -->
        <div v-else-if="routerError" class="text-center py-12">
          <div class="text-red-500 mb-4">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-12 h-12 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <p class="text-[var(--text)]">{{ routerError }}</p>
          <button
            @click="fetchFeaturedRouters"
            class="mt-4 px-4 py-2 text-[var(--accent)] hover:underline"
          >
            重试
          </button>
        </div>

        <!-- Router Cards Grid -->
        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <article
            v-for="(router, index) in featuredRouters"
            :key="router.id"
            @click="goToRouter(router.slug)"
            class="group bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 cursor-pointer hover:shadow-lg hover:border-[var(--accent-border)] transition-all duration-300"
          >
            <!-- Rank Badge -->
            <div class="flex items-center justify-between mb-4">
              <span
                class="inline-flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold"
                :class="index < 3 ? 'bg-[var(--accent)] text-white' : 'bg-[var(--social-bg)] text-[var(--text)]'"
              >
                {{ index + 1 }}
              </span>

              <!-- WiFi Badge -->
              <span
                v-if="router.wifi_generation"
                class="px-3 py-1 text-xs text-white rounded-full"
                :class="getWifiBadgeColor(router.wifi_generation)"
              >
                {{ router.wifi_generation }}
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
              <!-- CPU Score -->
              <div v-if="router.cpu_score" class="flex items-center gap-3">
                <span class="text-xs text-[var(--text)] w-12 flex-shrink-0">CPU</span>
                <div class="flex-1 h-2 bg-[var(--social-bg)] rounded-full overflow-hidden">
                  <div
                    class="h-full bg-gradient-to-r from-[var(--accent)] to-purple-400 rounded-full transition-all duration-500"
                    :style="{ width: `${Math.min((router.cpu_score / 100) * 100, 100)}%` }"
                  ></div>
                </div>
                <span class="text-xs font-mono text-[var(--text-h)] w-10 text-right">
                  {{ getScoreDisplay(router.cpu_score) }}
                </span>
              </div>

              <!-- Signal Score -->
              <div v-if="router.signal_score" class="flex items-center gap-3">
                <span class="text-xs text-[var(--text)] w-12 flex-shrink-0">信号</span>
                <div class="flex-1 h-2 bg-[var(--social-bg)] rounded-full overflow-hidden">
                  <div
                    class="h-full bg-gradient-to-r from-emerald-400 to-green-500 rounded-full transition-all duration-500"
                    :style="{ width: `${Math.min((router.signal_score / 100) * 100, 100)}%` }"
                  ></div>
                </div>
                <span class="text-xs font-mono text-[var(--text-h)] w-10 text-right">
                  {{ getScoreDisplay(router.signal_score) }}
                </span>
              </div>
            </div>

            <!-- Flashable Tag -->
            <div class="mt-4 pt-4 border-t border-[var(--border)]">
              <span
                v-if="router.flashable"
                class="inline-flex items-center gap-1 text-xs px-2 py-1 rounded"
                :class="router.flashable === 'yes' ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400'"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                {{ router.flashable === 'yes' ? '可刷机' : router.flashable === 'no' ? '不可刷机' : '未知' }}
              </span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- Compare CTA -->
    <section class="px-6 py-16 bg-[var(--social-bg)]">
      <div class="max-w-7xl mx-auto text-center">
        <h2 class="text-2xl md:text-3xl font-semibold text-[var(--text-h)] mb-4">
          还在纠结选择?
        </h2>
        <p class="text-[var(--text)] max-w-xl mx-auto mb-8">
          对比多款路由器的详细规格和性能评分，帮你找到最适合的选择。
        </p>

        <router-link
          to="/compare"
          class="inline-flex items-center gap-2 px-8 py-4 bg-[var(--accent)] text-white rounded-xl font-medium hover:opacity-90 transition-opacity"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2" />
          </svg>
          开始对比
        </router-link>
      </div>
    </section>
  </div>
</template>

<style scoped>
</style>