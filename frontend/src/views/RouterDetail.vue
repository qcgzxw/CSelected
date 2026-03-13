<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getRouterDetail } from '@/api/routers'
import type { Router } from '@/api/types'

const route = useRoute()
const router = useRouter()

// State
const routerData = ref<Router | null>(null)
const isLoading = ref(true)
const error = ref<string | null>(null)

// Get slug from route
const slug = computed(() => route.params.slug as string)

// Fetch router detail
async function fetchRouterDetail() {
  if (!slug.value) {
    error.value = 'Invalid router slug'
    isLoading.value = false
    return
  }

  isLoading.value = true
  error.value = null

  try {
    const response = await getRouterDetail(slug.value)
    routerData.value = response.data
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to load router details'
    console.error('Failed to fetch router detail:', e)
  } finally {
    isLoading.value = false
  }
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

// Get flashable label
function getFlashableLabel(flashable: string | null | undefined): { text: string; class: string } {
  switch (flashable) {
    case 'yes':
      return { text: '可刷机', class: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' }
    case 'no':
      return { text: '不可刷机', class: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400' }
    default:
      return { text: '未知', class: 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400' }
  }
}

// Open external link
function openLink(url: string | null | undefined) {
  if (url) {
    window.open(url, '_blank', 'noopener,noreferrer')
  }
}

// Go back
function goBack() {
  router.back()
}

onMounted(() => {
  fetchRouterDetail()
})
</script>

<template>
  <div class="min-h-screen">
    <!-- Loading State -->
    <div v-if="isLoading" class="max-w-5xl mx-auto px-6 py-12">
      <div class="animate-pulse">
        <div class="h-8 bg-[var(--social-bg)] rounded w-32 mb-8"></div>
        <div class="h-12 bg-[var(--social-bg)] rounded w-2/3 mb-4"></div>
        <div class="h-6 bg-[var(--social-bg)] rounded w-1/3 mb-12"></div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="md:col-span-2 h-96 bg-[var(--social-bg)] rounded-2xl"></div>
          <div class="h-96 bg-[var(--social-bg)] rounded-2xl"></div>
        </div>
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="max-w-5xl mx-auto px-6 py-16 text-center">
      <div class="text-red-500 mb-4">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      </div>
      <p class="text-[var(--text)] mb-4">{{ error }}</p>
      <div class="flex justify-center gap-4">
        <button
          @click="goBack"
          class="px-6 py-2 bg-[var(--bg)] border border-[var(--border)] text-[var(--text-h)] rounded-lg hover:bg-[var(--social-bg)] transition-colors"
        >
          返回
        </button>
        <button
          @click="fetchRouterDetail"
          class="px-6 py-2 bg-[var(--accent)] text-white rounded-lg hover:opacity-90 transition-opacity"
        >
          重试
        </button>
      </div>
    </div>

    <!-- Router Detail Content -->
    <div v-else-if="routerData" class="max-w-5xl mx-auto px-6 py-12">
      <!-- Back Link -->
      <button
        @click="goBack"
        class="inline-flex items-center gap-2 text-[var(--text)] hover:text-[var(--accent)] transition-colors mb-8"
      >
        <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
        </svg>
        返回
      </button>

      <!-- Header -->
      <div class="mb-10">
        <div class="flex items-center gap-3 mb-3">
          <span class="text-sm font-medium text-[var(--accent)]">{{ routerData.brand }}</span>
          <span
            v-if="routerData.wifi_generation"
            class="px-3 py-1 text-xs text-white rounded-full"
            :class="getWifiBadgeColor(routerData.wifi_generation)"
          >
            {{ routerData.wifi_generation }}
          </span>
          <span
            v-if="routerData.flashable"
            class="text-xs px-3 py-1 rounded-full"
            :class="getFlashableLabel(routerData.flashable).class"
          >
            {{ getFlashableLabel(routerData.flashable).text }}
          </span>
          <span v-if="routerData.series" class="text-xs text-[var(--text)]">
            {{ routerData.series }}
          </span>
        </div>

        <h1 class="text-3xl md:text-5xl font-semibold text-[var(--text-h)] mb-4">
          {{ routerData.model }}
        </h1>

        <!-- Score Overview -->
        <div class="flex flex-wrap gap-6">
          <div v-if="routerData.cpu_score" class="flex items-center gap-3">
            <div class="w-16 h-16 rounded-xl bg-[var(--accent-bg)] border border-[var(--accent-border)] flex flex-col items-center justify-center">
              <span class="text-xl font-bold text-[var(--accent)]">{{ getScoreDisplay(routerData.cpu_score) }}</span>
            </div>
            <div>
              <p class="text-sm text-[var(--text)]">CPU 性能</p>
              <div class="w-24 h-2 bg-[var(--social-bg)] rounded-full mt-1">
                <div
                  class="h-full bg-[var(--accent)] rounded-full"
                  :style="{ width: `${Math.min((routerData.cpu_score / 100) * 100, 100)}%` }"
                ></div>
              </div>
            </div>
          </div>

          <div v-if="routerData.signal_score" class="flex items-center gap-3">
            <div class="w-16 h-16 rounded-xl bg-emerald-100 dark:bg-emerald-900/30 border border-emerald-300 dark:border-emerald-700 flex flex-col items-center justify-center">
              <span class="text-xl font-bold text-emerald-600 dark:text-emerald-400">{{ getScoreDisplay(routerData.signal_score) }}</span>
            </div>
            <div>
              <p class="text-sm text-[var(--text)]">WiFi 信号</p>
              <div class="w-24 h-2 bg-[var(--social-bg)] rounded-full mt-1">
                <div
                  class="h-full bg-emerald-500 rounded-full"
                  :style="{ width: `${Math.min((routerData.signal_score / 100) * 100, 100)}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <!-- Main Content -->
        <div class="lg:col-span-2 space-y-8">
          <!-- Pros & Cons -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <!-- Pros -->
            <div v-if="routerData.content?.pros?.length" class="bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-200 dark:border-emerald-800 rounded-2xl p-6">
              <h3 class="text-lg font-semibold text-emerald-800 dark:text-emerald-300 mb-4 flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                优点
              </h3>
              <ul class="space-y-3">
                <li
                  v-for="(pro, index) in routerData.content.pros"
                  :key="index"
                  class="flex items-start gap-2 text-emerald-700 dark:text-emerald-400"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
                  </svg>
                  {{ pro }}
                </li>
              </ul>
            </div>

            <!-- Cons -->
            <div v-if="routerData.content?.cons?.length" class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-2xl p-6">
              <h3 class="text-lg font-semibold text-red-800 dark:text-red-300 mb-4 flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                缺点
              </h3>
              <ul class="space-y-3">
                <li
                  v-for="(con, index) in routerData.content.cons"
                  :key="index"
                  class="flex items-start gap-2 text-red-700 dark:text-red-400"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                  {{ con }}
                </li>
              </ul>
            </div>
          </div>

          <!-- Fit For / Not Fit For -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <!-- Fit For -->
            <div v-if="routerData.content?.fit_for?.length" class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6">
              <h3 class="text-lg font-semibold text-[var(--text-h)] mb-4 flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
                适合
              </h3>
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="(item, index) in routerData.content.fit_for"
                  :key="index"
                  class="px-3 py-1.5 bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400 rounded-lg text-sm"
                >
                  {{ item }}
                </span>
              </div>
            </div>

            <!-- Not Fit For -->
            <div v-if="routerData.content?.not_fit_for?.length" class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6">
              <h3 class="text-lg font-semibold text-[var(--text-h)] mb-4 flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" />
                </svg>
                不适合
              </h3>
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="(item, index) in routerData.content.not_fit_for"
                  :key="index"
                  class="px-3 py-1.5 bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400 rounded-lg text-sm"
                >
                  {{ item }}
                </span>
              </div>
            </div>
          </div>

          <!-- Detailed Specs -->
          <div class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6">
            <h3 class="text-xl font-semibold text-[var(--text-h)] mb-6">详细规格</h3>

            <div class="overflow-x-auto">
              <table class="w-full">
                <tbody class="divide-y divide-[var(--border)]">
                  <tr v-if="routerData.cpu_model">
                    <td class="py-3 text-[var(--text)] w-1/3">CPU 型号</td>
                    <td class="py-3 text-[var(--text-h)] font-mono">{{ routerData.cpu_model }}</td>
                  </tr>
                  <tr v-if="routerData.specs?.cpu_cores">
                    <td class="py-3 text-[var(--text)]">CPU 核心数</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.cpu_cores }} 核</td>
                  </tr>
                  <tr v-if="routerData.specs?.cpu_freq_ghz">
                    <td class="py-3 text-[var(--text)]">CPU 频率</td>
                    <td class="py-3 text-[var(--text-h)] font-mono">{{ routerData.specs.cpu_freq_ghz }} GHz</td>
                  </tr>
                  <tr v-if="routerData.specs?.cpu_arch">
                    <td class="py-3 text-[var(--text)]">CPU 架构</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.cpu_arch }}</td>
                  </tr>
                  <tr v-if="routerData.specs?.ram_mb">
                    <td class="py-3 text-[var(--text)]">RAM</td>
                    <td class="py-3 text-[var(--text-h)] font-mono">{{ routerData.specs.ram_mb }} MB</td>
                  </tr>
                  <tr v-if="routerData.specs?.flash_mb">
                    <td class="py-3 text-[var(--text)]">Flash</td>
                    <td class="py-3 text-[var(--text-h)] font-mono">{{ routerData.specs.flash_mb }} MB</td>
                  </tr>
                  <tr v-if="routerData.specs?.lan_ports">
                    <td class="py-3 text-[var(--text)]">LAN 端口</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.lan_ports }} 个</td>
                  </tr>
                  <tr v-if="routerData.specs?.wan_ports">
                    <td class="py-3 text-[var(--text)]">WAN 端口</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.wan_ports }} 个</td>
                  </tr>
                  <tr v-if="routerData.specs?.port_10g">
                    <td class="py-3 text-[var(--text)]">10G 端口</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.port_10g }} 个</td>
                  </tr>
                  <tr v-if="routerData.specs?.usb_ports">
                    <td class="py-3 text-[var(--text)]">USB 端口</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.specs.usb_ports }} 个</td>
                  </tr>
                  <tr v-if="routerData.features?.bands">
                    <td class="py-3 text-[var(--text)]">频段</td>
                    <td class="py-3 text-[var(--text-h)]">{{ (routerData.features.bands as string[]).join(' + ') }}</td>
                  </tr>
                  <tr v-if="routerData.features?.antenna_count">
                    <td class="py-3 text-[var(--text)]">天线数量</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.features.antenne_count }} 根</td>
                  </tr>
                  <tr v-if="routerData.features?.mesh !== undefined">
                    <td class="py-3 text-[var(--text)]">Mesh 支持</td>
                    <td class="py-3 text-[var(--text-h)]">{{ routerData.features.mesh ? '支持' : '不支持' }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Sources -->
          <div v-if="routerData.sources && Object.keys(routerData.sources).length > 0" class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6">
            <h3 class="text-xl font-semibold text-[var(--text-h)] mb-6">相关链接</h3>

            <div class="space-y-4">
              <div v-if="routerData.sources?.official?.length" class="flex items-start gap-3">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-[var(--text)] mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9" />
                </svg>
                <div>
                  <p class="text-sm font-medium text-[var(--text-h)] mb-2">官方网站</p>
                  <div class="flex flex-wrap gap-2">
                    <button
                      v-for="(url, index) in routerData.sources.official"
                      :key="index"
                      @click="openLink(url)"
                      class="text-sm text-[var(--accent)] hover:underline"
                    >
                      链接 {{ index + 1 }}
                    </button>
                  </div>
                </div>
              </div>

              <div v-if="routerData.sources?.jd?.length" class="flex items-start gap-3">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-[var(--text)] mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                </svg>
                <div>
                  <p class="text-sm font-medium text-[var(--text-h)] mb-2">京东商城</p>
                  <div class="flex flex-wrap gap-2">
                    <button
                      v-for="(url, index) in routerData.sources.jd"
                      :key="index"
                      @click="openLink(url)"
                      class="text-sm text-[var(--accent)] hover:underline"
                    >
                      商品链接 {{ index + 1 }}
                    </button>
                  </div>
                </div>
              </div>

              <div v-if="routerData.sources?.forums?.length" class="flex items-start gap-3">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-[var(--text)] mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M17 8h2a2 2 0 012 2v6a2 2 0 01-2 2h-2v4l-4-4H9a1.994 1.994 0 01-1.414-.586m0 0L11 14h4a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2v4l.586-.586z" />
                </svg>
                <div>
                  <p class="text-sm font-medium text-[var(--text-h)] mb-2">论坛讨论</p>
                  <div class="flex flex-wrap gap-2">
                    <button
                      v-for="(url, index) in routerData.sources.forums"
                      :key="index"
                      @click="openLink(url)"
                      class="text-sm text-[var(--accent)] hover:underline"
                    >
                      论坛 {{ index + 1 }}
                    </button>
                  </div>
                </div>
              </div>

              <div v-if="routerData.sources?.reviews?.length" class="flex items-start gap-3">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-[var(--text)] mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
                <div>
                  <p class="text-sm font-medium text-[var(--text-h)] mb-2">评测文章</p>
                  <div class="flex flex-wrap gap-2">
                    <button
                      v-for="(url, index) in routerData.sources.reviews"
                      :key="index"
                      @click="openLink(url)"
                      class="text-sm text-[var(--accent)] hover:underline"
                    >
                      评测 {{ index + 1 }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Sidebar - Price & Buy -->
        <div class="lg:col-span-1">
          <div class="sticky top-8 space-y-6">
            <!-- Price Card -->
            <div class="bg-[var(--bg)] border border-[var(--border)] rounded-2xl p-6">
              <p class="text-sm text-[var(--text)] mb-1">参考价格</p>
              <p class="text-4xl font-bold text-[var(--text-h)] mb-4">
                {{ formatPrice(routerData.price_cny) }}
              </p>

              <p v-if="routerData.commerce?.price_range" class="text-sm text-[var(--text)] mb-4">
                价格区间: {{ routerData.commerce.price_range }}
              </p>

              <!-- Buy Button -->
              <div class="space-y-3">
                <button
                  v-if="routerData.commerce?.jd_url"
                  @click="openLink(routerData.commerce.jd_url)"
                  class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-red-500 hover:bg-red-600 text-white rounded-xl font-medium transition-colors"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                  </svg>
                  在京东购买
                </button>

                <button
                  v-if="routerData.commerce?.affiliate_url"
                  @click="openLink(routerData.commerce.affiliate_url)"
                  class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-[var(--accent)] hover:opacity-90 text-white rounded-xl font-medium transition-opacity"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                  </svg>
                  返利链接
                </button>

                <p v-if="!routerData.commerce?.jd_url && !routerData.commerce?.affiliate_url" class="text-sm text-[var(--text)] text-center">
                  暂无购买链接
                </p>
              </div>

              <p class="text-xs text-[var(--text)] mt-4 text-center">
                通过链接购买可能获得返利，支持我们的工作
              </p>
            </div>

            <!-- Recommendation -->
            <div v-if="routerData.content?.recommendation" class="bg-[var(--social-bg)] rounded-2xl p-6">
              <h4 class="text-sm font-medium text-[var(--text-h)] mb-2">推荐理由</h4>
              <p class="text-sm text-[var(--text)]">{{ routerData.content.recommendation }}</p>
            </div>

            <!-- Risk Notes -->
            <div v-if="routerData.content?.risk_notes?.length" class="bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-2xl p-6">
              <h4 class="text-sm font-medium text-amber-800 dark:text-amber-300 mb-2 flex items-center gap-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                注意事项
              </h4>
              <ul class="text-sm text-amber-700 dark:text-amber-400 space-y-2">
                <li v-for="(note, index) in routerData.content.risk_notes" :key="index">
                  {{ note }}
                </li>
              </ul>
            </div>

            <!-- Last Updated -->
            <div v-if="routerData.updated_at" class="text-center">
              <p class="text-xs text-[var(--text)]">
                最后更新: {{ new Date(routerData.updated_at).toLocaleDateString('zh-CN') }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>