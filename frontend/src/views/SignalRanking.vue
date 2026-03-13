<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getSignalRanking } from '@/api/routers'
import type { Router } from '@/api/types'

const router = useRouter()

// State
const routers = ref<Router[]>([])
const isLoading = ref(true)
const error = ref<string | null>(null)
const limit = ref(20)

// Computed max score for scaling
const maxScore = computed(() => {
  const max = Math.max(...routers.value.map(r => r.signal_score || 0))
  return max || 100
})

// Fetch Signal ranking
async function fetchSignalRanking() {
  isLoading.value = true
  error.value = null

  try {
    const response = await getSignalRanking({ limit: limit.value })
    routers.value = response.data
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to load signal ranking'
    console.error('Failed to fetch signal ranking:', e)
  } finally {
    isLoading.value = false
  }
}

// Navigate to router detail
function goToRouter(slug: string) {
  router.push({ name: 'router-detail', params: { slug } })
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

// Handle limit change
function updateLimit(newLimit: number) {
  limit.value = newLimit
  fetchSignalRanking()
}

onMounted(() => {
  fetchSignalRanking()
})
</script>

<template>
  <div class="min-h-screen">
    <!-- Header -->
    <header class="px-6 py-12 border-b border-[var(--border)]">
      <div class="max-w-4xl mx-auto">
        <!-- Badge -->
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-900/30 border border-emerald-300 dark:border-emerald-700 text-emerald-700 dark:text-emerald-400 text-sm font-medium mb-4">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M8.111 16.404a5.5 5.5 0 017.778 0M12 20h.01m-7.08-7.071c3.904-3.905 10.236-3.905 14.141 0M1.394 9.393c5.857-5.857 15.355-5.857 21.213 0" />
          </svg>
          WiFi 信号榜
        </div>

        <h1 class="text-3xl md:text-5xl font-semibold text-[var(--text-h)] mb-4">
          路由器 WiFi 信号排名
        </h1>

        <p class="text-lg text-[var(--text)] leading-relaxed max-w-2xl">
          WiFi 信号强度决定了路由器的覆盖范围和穿墙能力。
          优秀的信号性能能够保证大户型、复杂户型的稳定网络覆盖，
          让你在家的每个角落都能享受流畅的网络体验。本榜单基于信号覆盖评分进行排名。
        </p>
      </div>
    </header>

    <!-- Content -->
    <div class="max-w-4xl mx-auto px-6 py-8">
      <!-- Controls -->
      <div class="flex items-center justify-between mb-8">
        <p class="text-[var(--text)]">
          共展示 <span class="font-semibold text-[var(--text-h)]">{{ routers.length }}</span> 款路由器
        </p>

        <div class="flex items-center gap-2">
          <label class="text-sm text-[var(--text)]">显示:</label>
          <select
            :value="limit"
            @change="updateLimit(parseInt(($event.target as HTMLSelectElement).value))"
            class="px-3 py-2 bg-[var(--bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
          >
            <option :value="10">Top 10</option>
            <option :value="20">Top 20</option>
            <option :value="50">Top 50</option>
            <option :value="100">Top 100</option>
          </select>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="isLoading" class="space-y-4">
        <div
          v-for="i in 10"
          :key="i"
          class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 animate-pulse"
        >
          <div class="flex items-center gap-4">
            <div class="w-10 h-10 bg-[var(--social-bg)] rounded-full"></div>
            <div class="flex-1">
              <div class="h-4 bg-[var(--social-bg)] rounded w-1/4 mb-2"></div>
              <div class="h-6 bg-[var(--social-bg)] rounded w-1/2"></div>
            </div>
          </div>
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
          @click="fetchSignalRanking"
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
        <p class="text-lg text-[var(--text-h)] mb-2">暂无数据</p>
        <p class="text-[var(--text)]">暂时没有信号评分数据</p>
      </div>

      <!-- Ranking List -->
      <div v-else class="space-y-4">
        <article
          v-for="(router, index) in routers"
          :key="router.id"
          @click="goToRouter(router.slug)"
          class="group bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6 cursor-pointer hover:shadow-lg hover:border-emerald-400 transition-all duration-300"
        >
          <div class="flex items-center gap-6">
            <!-- Rank -->
            <div
              class="flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center text-lg font-bold"
              :class="{
                'bg-amber-500 text-white': index === 0,
                'bg-slate-300 text-slate-700 dark:bg-slate-600 dark:text-slate-200': index === 1,
                'bg-amber-700 text-white/80': index === 2,
                'bg-[var(--social-bg)] text-[var(--text)]': index > 2
              }"
            >
              {{ index + 1 }}
            </div>

            <!-- Router Info -->
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-3 mb-1 flex-wrap">
                <span class="text-sm font-medium text-emerald-600 dark:text-emerald-400">{{ router.brand }}</span>
                <span
                  v-if="router.wifi_generation"
                  class="px-2 py-0.5 text-xs text-white rounded-full"
                  :class="getWifiBadgeColor(router.wifi_generation)"
                >
                  {{ router.wifi_generation }}
                </span>
                <span
                  v-if="router.features?.bands"
                  class="text-xs px-2 py-0.5 bg-[var(--code-bg)] text-[var(--text)] rounded"
                >
                  {{ (router.features.bands as string[]).join('/') }}
                </span>
              </div>

              <h3 class="text-lg font-semibold text-[var(--text-h)] group-hover:text-emerald-600 dark:group-hover:text-emerald-400 transition-colors truncate">
                {{ router.model }}
              </h3>
            </div>

            <!-- Price -->
            <div class="flex-shrink-0 text-right">
              <p class="text-lg font-bold text-[var(--text-h)]">
                {{ formatPrice(router.price_cny) }}
              </p>
              <p v-if="router.series" class="text-xs text-[var(--text)]">
                {{ router.series }}
              </p>
            </div>
          </div>

          <!-- Score Bar -->
          <div class="mt-4 pt-4 border-t border-[var(--border)]">
            <div class="flex items-center gap-4">
              <span class="text-sm font-medium text-[var(--text-h)] w-20 flex-shrink-0">WiFi 信号</span>
              <div class="flex-1 h-4 bg-[var(--social-bg)] rounded-full overflow-hidden">
                <div
                  class="h-full bg-gradient-to-r from-emerald-400 to-green-500 rounded-full transition-all duration-700"
                  :style="{ width: `${((router.signal_score || 0) / maxScore) * 100}%` }"
                ></div>
              </div>
              <span class="text-xl font-mono font-bold text-[var(--text-h)] w-16 text-right">
                {{ getScoreDisplay(router.signal_score) }}
              </span>
            </div>
          </div>
        </article>
      </div>
    </div>

    <!-- Navigation Footer -->
    <div class="max-w-4xl mx-auto px-6 py-8 border-t border-[var(--border)]">
      <div class="flex items-center justify-center gap-4">
        <router-link
          to="/routers"
          class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--bg)] border border-[var(--border)] rounded-lg font-medium text-[var(--text-h)] hover:bg-[var(--social-bg)] transition-colors"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 10h16M4 14h16M4 18h16" />
          </svg>
          路由器列表
        </router-link>

        <router-link
          to="/routers/cpu"
          class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--accent)] text-white rounded-lg font-medium hover:opacity-90 transition-opacity"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
          </svg>
          CPU 性能榜
        </router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>