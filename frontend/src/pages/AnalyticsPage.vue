<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">

      <!-- Header -->
      <div class="page-header">
        <div class="header-row">
          <div>
            <h1>Analytics</h1>
            <p>Momentum scoring, decay curves, breakout detection & multi-channel comparison.</p>
          </div>
          <div class="header-controls">
            <!-- Channel selector -->
            <select class="select-input" v-model="selectedChannelId" @change="loadAll">
              <option v-for="ch in channels" :key="ch.id" :value="ch.id">{{ ch.name }}</option>
            </select>
            <!-- Period tabs -->
            <div class="tabs">
              <button v-for="d in [30, 90, 365]" :key="d"
                class="tab" :class="{ active: days === d }"
                @click="days = d; loadCompare()">
                {{ d }}d
              </button>
            </div>
            <!-- CSV export -->
            <button class="btn btn-ghost btn-sm" @click="exportCsv" :disabled="!selectedChannelId">
              <Download :size="14" /> Export CSV
            </button>
          </div>
        </div>
      </div>

      <SpinnerLoader v-if="loading" text="Computing momentum…" />

      <template v-else>
        <!-- ── ROW 1: Momentum Score ──────────────────────────────────────── -->
        <div class="section-label">Channel Momentum Score</div>
        <div class="momentum-row mb-24" v-if="momentumData">
          <!-- Gauge card -->
          <div class="card momentum-gauge-card">
            <div class="gauge-wrap">
              <svg class="gauge-svg" viewBox="0 0 200 145">
                <!-- Background arc -->
                <path :d="arcPath(0, 100)" fill="none" stroke="var(--bg-hover)" stroke-width="14" stroke-linecap="round"/>
                <!-- Value arc -->
                <path :d="arcPath(0, momentumData.momentum.score)" fill="none"
                  :stroke="momentumColor" stroke-width="14" stroke-linecap="round"
                  class="gauge-fill"/>
              </svg>
              <div class="gauge-center">
                <span class="gauge-value">{{ momentumData.momentum.score.toFixed(0) }}</span>
                <span class="gauge-label">/ 100</span>
              </div>
            </div>
            <!-- Sub-scores -->
            <div class="sub-scores">
              <div class="sub-score">
                <span class="sub-label">Velocity</span>
                <div class="sub-bar-bg">
                  <div class="sub-bar-fill" :style="{ width: (momentumData.momentum.velocity_score / 40 * 100) + '%', background: '#6366f1' }" />
                </div>
                <span class="sub-val">{{ momentumData.momentum.velocity_score.toFixed(0) }}/40</span>
              </div>
              <div class="sub-score">
                <span class="sub-label">CTR</span>
                <div class="sub-bar-bg">
                  <div class="sub-bar-fill" :style="{ width: (momentumData.momentum.ctr_score / 30 * 100) + '%', background: '#10b981' }" />
                </div>
                <span class="sub-val">{{ momentumData.momentum.ctr_score.toFixed(0) }}/30</span>
              </div>
              <div class="sub-score">
                <span class="sub-label">Watch Time</span>
                <div class="sub-bar-bg">
                  <div class="sub-bar-fill" :style="{ width: (momentumData.momentum.watch_time_score / 30 * 100) + '%', background: '#f59e0b' }" />
                </div>
                <span class="sub-val">{{ momentumData.momentum.watch_time_score.toFixed(0) }}/30</span>
              </div>
            </div>
            <!-- Badge below bars — no overlap with arc -->
            <div class="gauge-meta">
              <span class="momentum-badge" :class="`mb-${momentumData.momentum.trend}`">
                <TrendingUp v-if="momentumData.momentum.trend === 'up'" :size="13" />
                <TrendingDown v-else-if="momentumData.momentum.trend === 'down'" :size="13" />
                <Minus v-else :size="13" />
                {{ momentumData.momentum.label }}
              </span>
            </div>
          </div>

          <!-- Breakout videos -->
          <div class="card breakout-card">
            <div class="card-header">
              <h3>Breakout Videos</h3>
              <p class="card-sub">Videos outperforming the channel median</p>
            </div>
            <div v-if="momentumData.breakout_videos.length === 0" class="empty-state">
              <Zap :size="28" style="opacity:.3" />
              <p>No breakouts detected in the past 14 days.</p>
            </div>
            <div v-else class="breakout-list">
              <div v-for="v in momentumData.breakout_videos" :key="v.video_id" class="breakout-item">
                <div class="breakout-left">
                  <span class="breakout-type-badge" :class="`bt-${v.breakout_type}`">{{ v.breakout_type }}</span>
                  <span class="breakout-title">{{ v.title }}</span>
                </div>
                <div class="breakout-right">
                  <span class="breakout-ratio">{{ v.performance_ratio.toFixed(1) }}×</span>
                  <span class="breakout-meta">vs median</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ── ROW 2: Content Decay Curves ───────────────────────────────── -->
        <div class="section-label">Content Decay Curves
          <span class="section-hint">How fast each video's views drop after publishing</span>
        </div>
        <div class="card mb-24" v-if="decayData">
          <div class="decay-legend">
            <span class="decay-chip dc-spike">Spike</span>
            <span class="decay-chip dc-steady">Steady</span>
            <span class="decay-chip dc-evergreen">Evergreen</span>
            <span class="decay-hint">Flatter curve = longer-lasting content</span>
          </div>
          <div class="decay-chart-wrap">
            <svg class="decay-svg" viewBox="0 0 700 200" preserveAspectRatio="none">
              <defs>
                <linearGradient v-for="c in decayData.curves" :key="'g'+c.video_id" :id="'g'+c.video_id" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" :stop-color="decayColor(c.decay_type)" stop-opacity="0.8"/>
                  <stop offset="100%" :stop-color="decayColor(c.decay_type)" stop-opacity="0.2"/>
                </linearGradient>
              </defs>
              <g v-for="c in decayData.curves" :key="c.video_id">
                <polyline
                  :points="decaySvgPoints(c.curve)"
                  fill="none"
                  :stroke="`url(#g${c.video_id})`"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  class="decay-line"
                />
              </g>
              <!-- Axis -->
              <line x1="0" y1="195" x2="700" y2="195" stroke="var(--border)" stroke-width="1"/>
              <text x="2" y="12" fill="var(--text-3)" font-size="10">Peak</text>
              <text x="660" y="192" fill="var(--text-3)" font-size="10">Day 30</text>
            </svg>
          </div>
          <div class="decay-table">
            <div v-for="c in decayData.curves" :key="c.video_id" class="decay-row">
              <span class="decay-chip-sm" :class="`dc-${c.decay_type}`">{{ c.decay_type }}</span>
              <span class="decay-vtitle">{{ c.title }}</span>
              <span class="decay-coeff">λ {{ c.decay_coefficient.toFixed(3) }}</span>
              <span class="decay-peak">{{ fmt(c.peak_views) }} peak</span>
            </div>
          </div>
        </div>

        <!-- ── ROW 3: Multi-channel comparison ───────────────────────────── -->
        <div class="section-label">Multi-Channel Comparison</div>
        <div class="card mb-24">
          <div class="compare-header">
            <div class="compare-metrics">
              <button v-for="m in compareMetrics" :key="m.key"
                class="metric-pill" :class="{ active: compareMetric === m.key }"
                @click="compareMetric = m.key; loadCompare()">
                {{ m.label }}
              </button>
            </div>
          </div>
          <SpinnerLoader v-if="compareLoading" text="Comparing channels…" style="padding:40px 0" />
          <MultiLineChart v-else-if="compareData" :dates="compareData.dates" :channels="compareData.channels" />
          <div v-else class="empty-state"><BarChart2 :size="28" style="opacity:.3" /><p>Add more channels to compare.</p></div>
        </div>

      </template>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Download, TrendingUp, TrendingDown, Minus, Zap, BarChart2 } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import SpinnerLoader from '@/components/ui/SpinnerLoader.vue'
import MultiLineChart from '@/components/charts/MultiLineChart.vue'
import api from '@/composables/useApi'
import type { Channel, MomentumResponse, DecayResponse, DecayPoint, ComparisonResponse } from '@/types'

const channels = ref<Channel[]>([])
const selectedChannelId = ref('')
const days = ref(30)
const loading = ref(true)
const compareLoading = ref(false)

const momentumData = ref<MomentumResponse | null>(null)
const decayData = ref<DecayResponse | null>(null)
const compareData = ref<ComparisonResponse | null>(null)
const compareMetric = ref('subscribers')

const compareMetrics = [
  { key: 'subscribers', label: 'Subscribers' },
  { key: 'daily_views', label: 'Daily Views' },
  { key: 'watch_time_hrs', label: 'Watch Time' },
  { key: 'ctr', label: 'CTR' },
]

function fmt(n: number) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
  return n.toString()
}

const momentumColor = computed(() => {
  const s = momentumData.value?.momentum.score ?? 0
  if (s >= 65) return '#10b981'
  if (s >= 40) return '#f59e0b'
  return '#ef4444'
})

// ── SVG gauge arc ────────────────────────────────────────────────────────────
// Arc sweeps clockwise from lower-left (135°) → top (270°) → lower-right (45°)
// All coordinates stay within the viewBox — no overflow.
function arcPath(from: number, to: number): string {
  const cx = 100, cy = 90, r = 74

  function pt(pct: number) {
    const deg = 135 + (pct / 100) * 270
    const rad = deg * Math.PI / 180
    return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) }
  }

  const s = pt(from)
  const e = pt(to)
  const sweepDeg = (to - from) / 100 * 270
  const large = sweepDeg > 180 ? 1 : 0

  return `M ${s.x.toFixed(2)} ${s.y.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${e.x.toFixed(2)} ${e.y.toFixed(2)}`
}

// ── Decay curve SVG ──────────────────────────────────────────────────────────
function decaySvgPoints(curve: DecayPoint[]): string {
  if (!curve.length) return ''
  const maxDay = Math.max(curve[curve.length - 1].day, 1)
  return curve.map(p => {
    const x = (p.day / maxDay) * 700
    const y = 195 - p.normalized * 185
    return `${x.toFixed(1)},${y.toFixed(1)}`
  }).join(' ')
}

function decayColor(type: string): string {
  return type === 'evergreen' ? '#10b981' : type === 'steady' ? '#6366f1' : '#ef4444'
}

async function loadMomentum() {
  if (!selectedChannelId.value) return
  const { data } = await api.get(`/analytics/momentum/${selectedChannelId.value}`)
  momentumData.value = data
}

async function loadDecay() {
  if (!selectedChannelId.value) return
  const { data } = await api.get(`/analytics/decay/${selectedChannelId.value}`)
  decayData.value = data
}

async function loadCompare() {
  if (!channels.value.length) return
  compareLoading.value = true
  try {
    const ids = channels.value.map(c => c.id).join(',')
    const { data } = await api.get(`/analytics/compare?channel_ids=${ids}&metric=${compareMetric.value}&days=${days.value}`)
    compareData.value = data
  } finally {
    compareLoading.value = false
  }
}

async function loadAll() {
  await Promise.all([loadMomentum(), loadDecay()])
}

async function exportCsv() {
  if (!selectedChannelId.value) return
  const url = `/api/v1/analytics/export/${selectedChannelId.value}?days=${days.value}`
  const a = document.createElement('a')
  a.href = url
  a.download = ''
  a.click()
}

onMounted(async () => {
  try {
    const { data } = await api.get('/channels')
    channels.value = data
    if (channels.value.length) {
      selectedChannelId.value = channels.value[0].id
      await Promise.all([loadAll(), loadCompare()])
    }
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.header-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }
.header-controls { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.select-input { padding: 7px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border); background: var(--bg-card); color: var(--text); font-size: .875rem; cursor: pointer; }
.mb-24 { margin-bottom: 24px; }
.section-label { font-size: .8125rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--text-3); margin-bottom: 12px; display: flex; align-items: center; gap: 10px; }
.section-hint { font-size: .78rem; font-weight: 400; text-transform: none; letter-spacing: 0; color: var(--text-3); }

/* Momentum */
.momentum-row { display: grid; grid-template-columns: 340px 1fr; gap: 18px; }
.momentum-gauge-card { display: flex; flex-direction: column; align-items: center; padding: 24px; }
/* gauge-wrap: sized so the full viewBox 0 0 200 145 is visible.
   Width 180px → height = 180 * 145/200 = 130.5px. Arc endpoints sit at
   y≈142 in viewBox which maps to ≈128px — fully within the wrap. */
.gauge-wrap { position: relative; width: 180px; height: 132px; margin-bottom: 12px; }
.gauge-svg { width: 100%; height: 100%; display: block; }
.gauge-fill { transition: stroke-dasharray 1s ease; }
/* Score label sits at screen ~y=60-80, well inside the arc arch */
.gauge-center { position: absolute; top: 48px; left: 0; right: 0; display: flex; flex-direction: column; align-items: center; }
.gauge-value { font-size: 2rem; font-weight: 800; color: var(--text); line-height: 1; }
.gauge-label { font-size: .75rem; color: var(--text-3); }
.gauge-meta { margin-top: 12px; }
.momentum-badge { display: inline-flex; align-items: center; gap: 5px; font-size: .8125rem; font-weight: 600; padding: 4px 12px; border-radius: 99px; }
.mb-up { background: #d1fae5; color: #065f46; }
.mb-down { background: #fee2e2; color: #991b1b; }
.mb-stable { background: var(--bg-hover); color: var(--text-2); }
.dark .mb-up { background: #064e3b; color: #6ee7b7; }
.dark .mb-down { background: #450a0a; color: #fca5a5; }
.sub-scores { width: 100%; display: flex; flex-direction: column; gap: 10px; }
.sub-score { display: flex; align-items: center; gap: 8px; }
.sub-label { font-size: .78rem; color: var(--text-3); width: 70px; flex-shrink: 0; }
.sub-bar-bg { flex: 1; height: 6px; background: var(--bg-hover); border-radius: 99px; overflow: hidden; }
.sub-bar-fill { height: 100%; border-radius: 99px; transition: width 1s cubic-bezier(.4,0,.2,1); }
.sub-val { font-size: .78rem; color: var(--text-3); width: 36px; text-align: right; flex-shrink: 0; }

.breakout-card { padding: 20px; }
.card-header { margin-bottom: 16px; }
.card-header h3 { font-size: 1rem; font-weight: 700; color: var(--text); }
.card-sub { font-size: .8125rem; color: var(--text-3); margin-top: 2px; }
.breakout-list { display: flex; flex-direction: column; gap: 10px; }
.breakout-item { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 10px 12px; background: var(--bg-hover); border-radius: var(--radius-sm); }
.breakout-left { display: flex; align-items: center; gap: 8px; min-width: 0; }
.breakout-type-badge { font-size: .72rem; font-weight: 700; padding: 2px 8px; border-radius: 99px; flex-shrink: 0; text-transform: capitalize; }
.bt-viral { background: #fce7f3; color: #9d174d; }
.bt-spike { background: #fee2e2; color: #991b1b; }
.bt-evergreen { background: #d1fae5; color: #065f46; }
.dark .bt-viral { background: #4a044e; color: #f0abfc; }
.dark .bt-spike { background: #450a0a; color: #fca5a5; }
.dark .bt-evergreen { background: #064e3b; color: #6ee7b7; }
.breakout-title { font-size: .875rem; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.breakout-right { display: flex; flex-direction: column; align-items: flex-end; flex-shrink: 0; }
.breakout-ratio { font-size: 1rem; font-weight: 700; color: var(--accent); }
.breakout-meta { font-size: .72rem; color: var(--text-3); }

/* Decay curves */
.decay-legend { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.decay-chip { font-size: .78rem; font-weight: 600; padding: 3px 10px; border-radius: 99px; }
.dc-spike { background: #fee2e2; color: #991b1b; }
.dc-steady { background: #eef2ff; color: #4338ca; }
.dc-evergreen { background: #d1fae5; color: #065f46; }
.dark .dc-spike { background: #450a0a; color: #fca5a5; }
.dark .dc-steady { background: #1e1b4b; color: #a5b4fc; }
.dark .dc-evergreen { background: #064e3b; color: #6ee7b7; }
.decay-hint { font-size: .78rem; color: var(--text-3); margin-left: auto; }
.decay-chart-wrap { width: 100%; margin-bottom: 16px; }
.decay-svg { width: 100%; height: 200px; }
.decay-line { transition: opacity .2s; }
.decay-line:hover { opacity: 0.5; }
.decay-table { display: flex; flex-direction: column; gap: 6px; }
.decay-row { display: flex; align-items: center; gap: 10px; font-size: .8125rem; }
.decay-chip-sm { font-size: .7rem; font-weight: 700; padding: 2px 7px; border-radius: 99px; flex-shrink: 0; }
.decay-vtitle { flex: 1; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.decay-coeff { color: var(--text-3); flex-shrink: 0; font-variant-numeric: tabular-nums; }
.decay-peak { color: var(--text-3); flex-shrink: 0; }

/* Compare */
.compare-header { margin-bottom: 16px; }
.compare-metrics { display: flex; gap: 6px; flex-wrap: wrap; }
.metric-pill { padding: 5px 14px; border-radius: 99px; font-size: .8125rem; font-weight: 500; border: 1px solid var(--border); background: transparent; color: var(--text-2); cursor: pointer; transition: all .15s; }
.metric-pill:hover { background: var(--bg-hover); color: var(--text); }
.metric-pill.active { background: var(--accent); border-color: var(--accent); color: #fff; }

.empty-state { display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 40px 0; color: var(--text-3); font-size: .875rem; }
</style>
