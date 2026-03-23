<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">

      <SpinnerLoader v-if="loading" text="Loading channel data…" />

      <template v-else-if="channel">
        <!-- Header -->
        <div class="page-header">
          <div class="ch-header">
            <button class="btn btn-ghost btn-sm back-btn" @click="router.back()">
              <ArrowLeft :size="15" /> Back
            </button>
            <div class="ch-identity">
              <div class="ch-avatar" :style="{ background: channel.color + '22', color: channel.color }">
                {{ channel.name[0] }}
              </div>
              <div>
                <h1>{{ channel.name }}</h1>
                <span class="ch-handle">{{ channel.handle }} · {{ channel.category }}</span>
              </div>
            </div>
            <div class="header-actions">
              <!-- Day range tabs -->
              <div class="tabs">
                <button v-for="d in [30,90,365]" :key="d"
                  class="tab" :class="{ active: days === d }"
                  @click="setDays(d)">
                  {{ d }}d
                </button>
              </div>
              <button class="btn btn-ghost btn-sm" @click="router.push(`/channels/${channel.id}/videos`)">
                <PlayCircle :size="15" /> Videos
              </button>
            </div>
          </div>
        </div>

        <!-- Stat cards -->
        <div class="grid-4 mb-24">
          <StatCard label="Subscribers" :value="channel.subscriber_count" format="compact" :delta="subDelta" icon-bg="#eef2ff" icon-color="#6366f1" class="animate-count stagger-1">
            <template #icon><Users2 :size="18" /></template>
          </StatCard>
          <StatCard label="Total Views" :value="channel.total_views" format="compact" :delta="5.4" icon-bg="#d1fae5" icon-color="#059669" class="animate-count stagger-2">
            <template #icon><Eye :size="18" /></template>
          </StatCard>
          <StatCard label="Videos" :value="channel.video_count" format="number" icon-bg="#fef3c7" icon-color="#d97706" class="animate-count stagger-3">
            <template #icon><PlayCircle :size="18" /></template>
          </StatCard>
          <StatCard label="Avg CTR" :value="avgCtr" format="percent" :delta="0.3" icon-bg="#fce7f3" icon-color="#db2777" class="animate-count stagger-4">
            <template #icon><MousePointerClick :size="18" /></template>
          </StatCard>
        </div>

        <SpinnerLoader v-if="metricsLoading" text="Fetching metrics…" />

        <template v-else-if="metrics.length">
          <!-- Charts row -->
          <div class="charts-row mb-24">
            <div class="card chart-card">
              <div class="chart-header">
                <div>
                  <h3>Subscriber Growth</h3>
                  <p style="font-size:.82rem">Over the last {{ days }} days</p>
                </div>
                <span class="trend-chip trend-up">▲ Growing</span>
              </div>
              <LineChart :data="metrics" metric="subscribers" :color="channel.color" label="Subscribers" />
            </div>
            <div class="card chart-card">
              <div class="chart-header">
                <h3>Daily Views</h3>
                <p style="font-size:.82rem">Views per day</p>
              </div>
              <BarChart :data="metrics" :color="channel.color" />
            </div>
          </div>

          <!-- Secondary metrics row -->
          <div class="charts-row">
            <div class="card chart-card">
              <div class="chart-header">
                <h3>Watch Time (hrs)</h3>
              </div>
              <LineChart :data="metrics" metric="watch_time_hrs" color="#10b981" label="Watch Time hrs" />
            </div>
            <div class="card chart-card">
              <div class="chart-header">
                <h3>Impressions</h3>
              </div>
              <LineChart :data="metrics" metric="impressions" color="#f59e0b" label="Impressions" />
            </div>
          </div>
        </template>
      </template>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Users2, Eye, PlayCircle, MousePointerClick } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import StatCard from '@/components/ui/StatCard.vue'
import SpinnerLoader from '@/components/ui/SpinnerLoader.vue'
import LineChart from '@/components/charts/LineChart.vue'
import BarChart from '@/components/charts/BarChart.vue'
import api from '@/composables/useApi'
import type { Channel, MetricPoint } from '@/types'

const route = useRoute()
const router = useRouter()
const channel = ref<Channel | null>(null)
const metrics = ref<MetricPoint[]>([])
const loading = ref(true)
const metricsLoading = ref(false)
const days = ref(30)

const avgCtr = computed(() => {
  if (!metrics.value.length) return 0
  const avg = metrics.value.reduce((a, m) => a + m.ctr, 0) / metrics.value.length
  return parseFloat((avg * 100).toFixed(2))
})

const subDelta = computed(() => {
  if (metrics.value.length < 2) return 0
  const first = metrics.value[0].subscribers
  const last = metrics.value[metrics.value.length - 1].subscribers
  return parseFloat(((last - first) / first * 100).toFixed(1))
})

async function fetchMetrics() {
  metricsLoading.value = true
  try {
    const { data } = await api.get(`/channels/${route.params.id}/metrics?days=${days.value}`)
    metrics.value = data.data
  } finally {
    metricsLoading.value = false
  }
}

async function setDays(d: number) {
  days.value = d
  await fetchMetrics()
}

onMounted(async () => {
  try {
    const { data } = await api.get(`/channels/${route.params.id}`)
    channel.value = data
    await fetchMetrics()
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.ch-header { display: flex; flex-direction: column; gap: 12px; }
.back-btn { margin-bottom: 4px; }
.ch-identity { display: flex; align-items: center; gap: 14px; }
.ch-avatar { width: 52px; height: 52px; border-radius: 12px; font-size: 1.5rem; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ch-handle { font-size: .875rem; color: var(--text-3); }
.header-actions { display: flex; align-items: center; gap: 10px; margin-top: 4px; }
.mb-24 { margin-bottom: 24px; }
.charts-row { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.chart-card { }
.chart-header { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px; }
.trend-chip { font-size: .78rem; font-weight: 600; padding: 3px 9px; border-radius: 99px; }
.trend-up { background: #d1fae5; color: #065f46; }
.dark .trend-up { background: #064e3b; color: #6ee7b7; }
</style>
