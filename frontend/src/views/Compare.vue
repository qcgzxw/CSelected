<script setup lang="ts">
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { getRouters, compareRouters } from '@/api/routers'
import type { Router } from '@/api/types'

const router = useRouter()

// State
const availableRouters = ref<Router[]>([])
const selectedSlugs = ref<string[]>([])
const compareData = ref<{ routers: Router[]; conclusion: string } | null>(null)
const isLoadingRouters = ref(true)
const isLoadingCompare = ref(false)
const error = ref<string | null>(null)

// Selector dropdown
const showDropdown = ref(false)
const searchQuery = ref('')

// Max 3 routers for comparison
const maxSelection = 3

// Filtered routers for selector
const filteredRouters = computed(() => {
  if (!searchQuery.value) return availableRouters.value

  const query = searchQuery.value.toLowerCase()
  return availableRouters.value.filter(r =>
    r.model.toLowerCase().includes(query) ||
    r.brand.toLowerCase().includes(query)
  )
})

// Selected router objects
const selectedRouters = computed(() => {
  return selectedSlugs.value
    .map(slug => availableRouters.value.find(r => r.slug === slug))
    .filter((r): r is Router => r !== undefined)
})

// Can add more routers
const canAddMore = computed(() => selectedSlugs.value.length < maxSelection)

// Available options for dropdown (exclude already selected)
const availableForSelection = computed(() => {
  return filteredRouters.value.filter(r => !selectedSlugs.value.includes(r.slug))
})

// Fetch available routers
async function fetchAvailableRouters() {
  isLoadingRouters.value = true
  error.value = null

  try {
    const response = await getRouters({ per_page: 100 })
    availableRouters.value = response.data
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to load routers'
    console.error('Failed to fetch routers:', e)
  } finally {
    isLoadingRouters.value = false
  }
}

// Add router to selection
function addRouter(router: Router) {
  if (selectedSlugs.value.length < maxSelection && !selectedSlugs.value.includes(router.slug)) {
    selectedSlugs.value.push(router.slug)
    searchQuery.value = ''
    showDropdown.value = false

    if (selectedSlugs.value.length >= 2) {
      fetchCompareData()
    }
  }
}

// Remove router from selection
function removeRouter(slug: string) {
  selectedSlugs.value = selectedSlugs.value.filter(s => s !== slug)
  compareData.value = null
}

// Fetch comparison data
async function fetchCompareData() {
  if (selectedSlugs.value.length < 2) {
    compareData.value = null
    return
  }

  isLoadingCompare.value = true

  try {
    const response = await compareRouters(selectedSlugs.value)
    compareData.value = response.data
  } catch (e) {
    console.error('Failed to fetch compare data:', e)
    // Continue without conclusion - we can still show specs
  } finally {
    isLoadingCompare.value = false
  }
}

// Format price
function formatPrice(price: number | null | undefined): string {
  if (price === null || price === undefined) return 'N/A'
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

// Open external link
function openLink(url: string | null | undefined) {
  if (url) {
    window.open(url, '_blank', 'noopener,noreferrer')
  }
}

// Navigate to router detail
function goToRouterDetail(slug: string) {
  router.push({ name: 'router-detail', params: { slug } })
}

// Determine best value in a row
function getBestValue(values: (string | number | null | undefined)[], currentValue: string | number | null | undefined): boolean {
  // For prices, lower is better
  const numericValues = values.map(v => {
    if (typeof v === 'number') return v
    if (typeof v === 'string') {
      const num = parseFloat(v.replace(/[^0-9.]/g, ''))
      return isNaN(num) ? null : num
    }
    return null
  }).filter(v => v !== null) as number[]

  if (numericValues.length === 0) return false

  const minValue = Math.min(...numericValues)
  const currentNumeric = typeof currentValue === 'number' ? currentValue :
    typeof currentValue === 'string' ? parseFloat(currentValue.replace(/[^0-9.]/g, '')) : null

  return currentNumeric !== null && currentNumeric === minValue
}

// Determine best score (higher is better)
function getBestScore(values: (number | null | undefined)[], currentValue: number | null | undefined): boolean {
  const validValues = values.filter(v => v !== null && v !== undefined) as number[]
  if (validValues.length === 0) return false

  const maxValue = Math.max(...validValues)
  return currentValue !== null && currentValue !== undefined && currentValue === maxValue
}

onMounted(() => {
  fetchAvailableRouters()
})

// Watch for selection changes to trigger comparison
watch(selectedSlugs, (newVal, oldVal) => {
  if (newVal.length >= 2 && newVal.length !== oldVal?.length) {
    fetchCompareData()
  }
})
</script>

<template>
  <div class="min-h-screen">
    <!-- Header -->
    <header class="px-6 py-12 border-b border-[var(--border)]">
      <div class="max-w-5xl mx-auto">
        <h1 class="text-3xl md:text-5xl font-semibold text-[var(--text-h)] mb-4">
          对比路由器
        </h1>
        <p class="text-lg text-[var(--text)]">
          选择 2-3 款路由器进行规格和性能对比
        </p>
      </div>
    </header>

    <div class="max-w-5xl mx-auto px-6 py-8">
      <!-- Router Selector -->
      <section class="mb-12">
        <h2 class="text-xl font-semibold text-[var(--text-h)] mb-4">选择要对比的路由器</h2>

        <!-- Loading State -->
        <div v-if="isLoadingRouters" class="flex gap-3">
          <div
            v-for="i in 3"
            :key="i"
            class="w-64 h-16 bg-[var(--social-bg)] rounded-xl animate-pulse"
          ></div>
        </div>

        <!-- Selected Routers -->
        <div v-else class="flex flex-wrap gap-3 mb-4">
          <!-- Router Pills -->
          <div
            v-for="slug in selectedSlugs"
            :key="slug"
            class="flex items-center gap-2 px-4 py-2 bg-[var(--accent-bg)] border border-[var(--accent-border)] rounded-full"
          >
            <span class="text-sm font-medium text-[var(--accent)]">
              {{ availableRouters.find(r => r.slug === slug)?.model }}
            </span>
            <button
              @click="removeRouter(slug)"
              class="w-5 h-5 flex items-center justify-center rounded-full bg-[var(--accent)] text-white hover:opacity-80 transition-opacity"
            >
              <svg xmlns="http://www.w3.org/2000/svg" class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="3">
                <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Add Button -->
          <div v-if="canAddMore" class="relative">
            <button
              @click="showDropdown = !showDropdown"
              class="flex items-center gap-2 px-4 py-2 bg-[var(--bg)] border border-[var(--border)] rounded-full text-[var(--text)] hover:border-[var(--accent)] transition-colors"
            >
              <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4" />
              </svg>
              添加路由器
            </button>

            <!-- Dropdown -->
            <div
              v-if="showDropdown"
              class="absolute top-full left-0 mt-2 w-72 bg-[var(--bg)] border border-[var(--border)] rounded-xl shadow-lg z-10"
            >
              <div class="p-3 border-b border-[var(--border)]">
                <input
                  v-model="searchQuery"
                  type="text"
                  placeholder="搜索路由器..."
                  class="w-full px-3 py-2 bg-[var(--social-bg)] border border-[var(--border)] rounded-lg text-[var(--text-h)] focus:outline-none focus:border-[var(--accent)] transition-colors"
                />
              </div>
              <div class="max-h-64 overflow-y-auto">
                <button
                  v-for="router in availableForSelection"
                  :key="router.slug"
                  @click="addRouter(router)"
                  class="w-full px-4 py-3 text-left hover:bg-[var(--social-bg)] transition-colors flex items-center justify-between"
                >
                  <div>
                    <span class="text-sm text-[var(--accent)]">{{ router.brand }}</span>
                    <p class="text-[var(--text-h)]">{{ router.model }}</p>
                  </div>
                  <span
                    v-if="router.wifi_generation"
                    class="px-2 py-0.5 text-xs text-white rounded-full"
                    :class="getWifiBadgeColor(router.wifi_generation)"
                  >
                    {{ router.wifi_generation }}
                  </span>
                </button>
                <p v-if="availableForSelection.length === 0" class="px-4 py-3 text-sm text-[var(--text)]">
                  没有找到匹配的路由器
                </p>
              </div>
            </div>
          </div>
        </div>

        <p class="text-sm text-[var(--text)]">
          已选择 {{ selectedSlugs.length }}/{{ maxSelection }} 款路由器
        </p>
      </section>

      <!-- Empty State -->
      <div v-if="selectedSlugs.length < 2" class="text-center py-16 bg-[var(--social-bg)] rounded-2xl">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto text-[var(--text)] mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2" />
        </svg>
        <p class="text-lg text-[var(--text-h)] mb-2">请选择至少 2 款路由器</p>
        <p class="text-[var(--text)]">从上方下拉菜单中选择要对比的路由器</p>
      </div>

      <!-- Comparison Table -->
      <section v-else>
        <div class="overflow-x-auto">
          <table class="w-full min-w-[600px]">
            <thead>
              <tr>
                <th class="p-4 text-left text-sm font-medium text-[var(--text)] w-40 bg-[var(--social-bg)] rounded-tl-xl">
                  规格
                </th>
                <th
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center bg-[var(--bg)] border-x border-[var(--border)]"
                >
                  <div class="flex flex-col items-center">
                    <span class="text-sm text-[var(--accent)] mb-1">{{ router.brand }}</span>
                    <h3 class="text-lg font-semibold text-[var(--text-h)]">{{ router.model }}</h3>
                    <button
                      @click="goToRouterDetail(router.slug)"
                      class="text-sm text-[var(--accent)] hover:underline mt-2"
                    >
                      查看详情
                    </button>
                  </div>
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[var(--border)]">
              <!-- Basic Info -->
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">价格</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)]"
                  :class="{ 'bg-emerald-50 dark:bg-emerald-900/20': getBestValue(selectedRouters.map(r => r.price_cny), router.price_cny) }"
                >
                  <span class="text-xl font-bold text-[var(--text-h)]">{{ formatPrice(router.price_cny) }}</span>
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">WiFi 标准</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)]"
                >
                  <span
                    v-if="router.wifi_generation"
                    class="px-3 py-1 text-sm text-white rounded-full"
                    :class="getWifiBadgeColor(router.wifi_generation)"
                  >
                    {{ router.wifi_generation }}
                  </span>
                  <span v-else class="text-[var(--text)]">N/A</span>
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">可刷机</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)]"
                >
                  <span
                    v-if="router.flashable"
                    class="px-3 py-1 text-sm rounded-full"
                    :class="router.flashable === 'yes' ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'"
                  >
                    {{ router.flashable === 'yes' ? '可刷机' : router.flashable === 'no' ? '不可刷' : '未知' }}
                  </span>
                  <span v-else class="text-[var(--text)]">N/A</span>
                </td>
              </tr>

              <!-- Scores -->
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">CPU 性能</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)]"
                  :class="{ 'bg-emerald-50 dark:bg-emerald-900/20': getBestScore(selectedRouters.map(r => r.cpu_score), router.cpu_score) }"
                >
                  <div class="flex flex-col items-center">
                    <span class="text-2xl font-bold text-[var(--accent)]">{{ getScoreDisplay(router.cpu_score) }}</span>
                    <div class="w-24 h-2 bg-[var(--social-bg)] rounded-full mt-1">
                      <div
                        class="h-full bg-[var(--accent)] rounded-full"
                        :style="{ width: `${Math.min((router.cpu_score || 0) / 100 * 100, 100)}%` }"
                      ></div>
                    </div>
                  </div>
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">WiFi 信号</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)]"
                  :class="{ 'bg-emerald-50 dark:bg-emerald-900/20': getBestScore(selectedRouters.map(r => r.signal_score), router.signal_score) }"
                >
                  <div class="flex flex-col items-center">
                    <span class="text-2xl font-bold text-emerald-600 dark:text-emerald-400">{{ getScoreDisplay(router.signal_score) }}</span>
                    <div class="w-24 h-2 bg-[var(--social-bg)] rounded-full mt-1">
                      <div
                        class="h-full bg-emerald-500 rounded-full"
                        :style="{ width: `${Math.min((router.signal_score || 0) / 100 * 100, 100)}%` }"
                      ></div>
                    </div>
                  </div>
                </td>
              </tr>

              <!-- Specs -->
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">CPU 型号</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.cpu_model || 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">CPU 核心</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.cpu_cores ? `${router.specs.cpu_cores} 核` : 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">RAM</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.ram_mb ? `${router.specs.ram_mb} MB` : 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">Flash</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.flash_mb ? `${router.specs.flash_mb} MB` : 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">LAN 端口</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.lan_ports || 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">WAN 端口</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.wan_ports || 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">10G 端口</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.port_10g || 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">USB 端口</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)] font-mono"
                >
                  {{ router.specs?.usb_ports || 'N/A' }}
                </td>
              </tr>
              <tr>
                <td class="p-4 text-[var(--text)] font-medium">Mesh</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] text-[var(--text-h)]"
                >
                  {{ router.features?.mesh ? '支持' : '不支持' }}
                </td>
              </tr>

              <!-- Quick Actions (Last Row) -->
              <tr class="bg-[var(--social-bg)] rounded-b-xl">
                <td class="p-4 text-[var(--text)] font-medium rounded-bl-xl">购买链接</td>
                <td
                  v-for="router in selectedRouters"
                  :key="router.id"
                  class="p-4 text-center border-x border-[var(--border)] rounded-br-xl"
                >
                  <div class="flex flex-col gap-2">
                    <button
                      v-if="router.commerce?.jd_url"
                      @click="openLink(router.commerce.jd_url)"
                      class="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg text-sm font-medium transition-colors"
                    >
                      京东购买
                    </button>
                    <button
                      v-else-if="router.commerce?.affiliate_url"
                      @click="openLink(router.commerce.affiliate_url)"
                      class="px-4 py-2 bg-[var(--accent)] hover:opacity-90 text-white rounded-lg text-sm font-medium transition-opacity"
                    >
                      返利购买
                    </button>
                    <span v-else class="text-sm text-[var(--text)]">暂无链接</span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Loading / Conclusion -->
        <div v-if="isLoadingCompare" class="mt-8 text-center py-8">
          <div class="inline-block w-8 h-8 border-2 border-[var(--accent)] border-t-transparent rounded-full animate-spin"></div>
          <p class="text-[var(--text)] mt-4">正在分析对比...</p>
        </div>

        <!-- Conclusion -->
        <div v-else-if="compareData?.conclusion" class="mt-8 bg-[var(--accent-bg)] border border-[var(--accent-border)] rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-[var(--accent)] mb-3 flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            对比结论
          </h3>
          <p class="text-[var(--text)]">{{ compareData.conclusion }}</p>
        </div>

        <!-- Quick Actions -->
        <div class="mt-8 flex flex-wrap justify-center gap-4">
          <router-link
            v-for="router in selectedRouters"
            :key="router.id"
            :to="{ name: 'router-detail', params: { slug: router.slug } }"
            class="inline-flex items-center gap-2 px-6 py-3 bg-[var(--bg)] border border-[var(--border)] rounded-lg font-medium text-[var(--text-h)] hover:bg-[var(--social-bg)] transition-colors"
          >
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            查看 {{ router.model }} 详情
          </router-link>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
</style>