<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">

      <div class="page-header">
        <h1>Connect Platforms</h1>
        <p>Unify your creator presence across platforms and discover cross-audience resonance.</p>
      </div>

      <!-- ── Connected platforms dashboard ─────────────────────────────── -->
      <template v-if="connected.length > 0">
        <div class="section-label">Connected Platforms</div>
        <div class="connected-grid mb-28">
          <div v-for="conn in connected" :key="conn.id" class="conn-card animate-count">
            <div class="conn-top">
              <div class="conn-icon-wrap" :style="{ background: platformMeta(conn.platform).bg }">
                <span class="conn-icon">{{ platformMeta(conn.platform).icon }}</span>
              </div>
              <div class="conn-info">
                <p class="conn-name">{{ platformMeta(conn.platform).label }}</p>
                <p class="conn-handle">{{ connHandle(conn) }}</p>
              </div>
              <button class="btn btn-ghost btn-sm disconnect-btn" @click="disconnect(conn.platform)">
                <Unlink :size="13" /> Disconnect
              </button>
            </div>
            <!-- Stats row -->
            <div class="conn-stats">
              <div v-for="(v, k) in connStats(conn)" :key="k" class="conn-stat">
                <span class="conn-stat-val">{{ fmtStat(v) }}</span>
                <span class="conn-stat-key">{{ k }}</span>
              </div>
            </div>
            <!-- Sparkline area -->
            <div class="conn-chart-area">
              <canvas :ref="el => registerCanvas(conn.platform, el)" class="platform-spark" />
            </div>
          </div>
        </div>

        <!-- ── Resonance Map ──────────────────────────────────────────── -->
        <div class="section-label">Cross-Platform Resonance Map
          <span class="section-hint">Which content themes perform across all your platforms</span>
        </div>
        <div class="card mb-28" v-if="resonanceData">
          <div class="resonance-insight">
            <Sparkles :size="16" style="flex-shrink:0;color:var(--accent)" />
            <p>{{ resonanceData.insight }}</p>
          </div>
          <div class="resonance-table-wrap">
            <table class="resonance-table">
              <thead>
                <tr>
                  <th class="theme-col">Theme</th>
                  <th v-for="p in resonanceData.platforms" :key="p" class="platform-col">
                    <span class="platform-th-icon">{{ platformMeta(p).icon }}</span>
                    {{ platformMeta(p).label }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="theme in resonanceData.themes" :key="theme.theme">
                  <td class="theme-cell">
                    <span class="theme-name">{{ theme.theme }}</span>
                    <span class="theme-desc">{{ theme.description }}</span>
                  </td>
                  <td v-for="p in resonanceData.platforms" :key="p" class="score-cell">
                    <div class="score-bar-wrap">
                      <div class="score-bar" :style="{ width: (theme.scores[p] || 0) + '%', background: scoreColor(theme.scores[p] || 0) }" />
                    </div>
                    <span class="score-num">{{ Math.round(theme.scores[p] || 0) }}</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>

      <!-- ── Available platforms ────────────────────────────────────────── -->
      <div class="section-label">{{ connected.length > 0 ? 'Add More Platforms' : 'Available Platforms' }}</div>
      <div class="platform-grid">
        <div v-for="p in availablePlatforms" :key="p.id"
          class="platform-card animate-count"
          :class="{ 'is-connected': isConnected(p.id), 'is-coming': p.status === 'coming' }">
          <div class="platform-icon-wrap" :style="{ background: p.bg }">
            <span class="platform-icon-emoji">{{ p.icon }}</span>
          </div>
          <div class="platform-info">
            <p class="platform-name">{{ p.label }}</p>
            <p class="platform-metrics-desc">{{ p.metrics }}</p>
          </div>
          <div class="platform-action">
            <span v-if="isConnected(p.id)" class="badge badge-green">Connected</span>
            <span v-else-if="p.status === 'coming'" class="badge badge-amber">Coming Soon</span>
            <button v-else class="btn btn-sm"
              :disabled="connecting === p.id"
              @click="openConnect(p.id)">
              <template v-if="connecting === p.id">
                <span class="spinner-sm" /> Connecting…
              </template>
              <template v-else>
                <Link2 :size="13" /> Connect
              </template>
            </button>
          </div>
        </div>
      </div>

      <!-- ── OAuth modal ─────────────────────────────────────────────────── -->
      <Transition name="modal">
        <div v-if="oauthModal" class="modal-overlay" @click.self="oauthModal = null">
          <div class="modal-card">
            <div class="modal-header">
              <div class="modal-platform-icon" :style="{ background: platformMeta(oauthModal).bg }">
                {{ platformMeta(oauthModal).icon }}
              </div>
              <div>
                <h3>Connect {{ platformMeta(oauthModal).label }}</h3>
                <p class="modal-sub">Authorize read-only access to your analytics data.</p>
              </div>
            </div>
            <div class="modal-scopes">
              <div v-for="s in platformMeta(oauthModal).scopes" :key="s" class="scope-row">
                <CheckCircle2 :size="15" style="color:#10b981;flex-shrink:0" />
                <span>{{ s }}</span>
              </div>
            </div>
            <div class="modal-actions">
              <button class="btn btn-ghost" @click="oauthModal = null">Cancel</button>
              <button class="btn btn-primary" @click="confirmConnect(oauthModal)" :disabled="connecting !== null">
                <template v-if="connecting">
                  <span class="spinner-sm" /> Authorizing…
                </template>
                <template v-else>
                  Authorize & Connect
                </template>
              </button>
            </div>
          </div>
        </div>
      </Transition>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { Link2, Unlink, Sparkles, CheckCircle2 } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import api from '@/composables/useApi'
import type { PlatformConnection, ResonanceMapResponse } from '@/types'
import {
  Chart as ChartJS, CategoryScale, LinearScale, PointElement,
  LineElement, Filler, Tooltip,
} from 'chart.js'
import { Line } from 'vue-chartjs'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler, Tooltip)

const connected = ref<PlatformConnection[]>([])
const resonanceData = ref<ResonanceMapResponse | null>(null)
const oauthModal = ref<string | null>(null)
const connecting = ref<string | null>(null)
const canvasRefs: Record<string, HTMLCanvasElement | null> = {}
const chartInstances: Record<string, ChartJS | null> = {}

const availablePlatforms = [
  {
    id: 'twitch', label: 'Twitch', icon: '🎮', bg: '#ede9fe', status: 'available',
    metrics: 'Followers, avg viewers, peak viewers, clips views',
    scopes: ['Read follower count & growth', 'Read stream view metrics', 'Read clip performance data'],
  },
  {
    id: 'substack', label: 'Substack', icon: '✉️', bg: '#d1fae5', status: 'available',
    metrics: 'Subscribers, open rate, paid ratio, posts',
    scopes: ['Read subscriber count & growth', 'Read email open rates', 'Read paid subscriber data'],
  },
  {
    id: 'spotify', label: 'Spotify Podcasts', icon: '🎙️', bg: '#dcfce7', status: 'available',
    metrics: 'Streams, monthly listeners, followers, episodes',
    scopes: ['Read podcast stream counts', 'Read monthly listener data', 'Read follower growth'],
  },
  {
    id: 'patreon', label: 'Patreon', icon: '🧡', bg: '#fff7ed', status: 'coming',
    metrics: 'Patrons, MRR, tier breakdown',
    scopes: [],
  },
  {
    id: 'instagram', label: 'Instagram', icon: '📸', bg: '#fce7f3', status: 'coming',
    metrics: 'Followers, reach, Reels plays',
    scopes: [],
  },
  {
    id: 'tiktok', label: 'TikTok', icon: '🎵', bg: '#f0fdf4', status: 'coming',
    metrics: 'Followers, video views, profile visits',
    scopes: [],
  },
]

const PLATFORM_META: Record<string, { icon: string; label: string; bg: string; scopes: string[] }> = {}
availablePlatforms.forEach(p => {
  PLATFORM_META[p.id] = { icon: p.icon, label: p.label, bg: p.bg, scopes: p.scopes ?? [] }
})
PLATFORM_META['youtube'] = { icon: '▶️', label: 'YouTube', bg: '#fee2e2', scopes: [] }

function platformMeta(id: string) {
  return PLATFORM_META[id] ?? { icon: '🔗', label: id, bg: '#f3f4f6', scopes: [] }
}

function isConnected(id: string) {
  return connected.value.some(c => c.platform === id)
}

function connHandle(conn: PlatformConnection): string {
  const s = conn.stats as Record<string, unknown>
  return (s['username'] as string) ?? (s['publication'] as string) ?? (s['show_name'] as string) ?? ''
}

function connStats(conn: PlatformConnection): Record<string, unknown> {
  const s = { ...conn.stats } as Record<string, unknown>
  delete s['username']; delete s['publication']; delete s['show_name']
  const keys = Object.keys(s).slice(0, 4)
  const result: Record<string, unknown> = {}
  keys.forEach(k => { result[k.replace(/_/g, ' ')] = s[k] })
  return result
}

function fmtStat(v: unknown): string {
  const n = Number(v)
  if (isNaN(n)) return String(v)
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
  if (n < 1 && n > 0) return (n * 100).toFixed(1) + '%'
  return n.toFixed(0)
}

function scoreColor(score: number): string {
  if (score >= 80) return '#10b981'
  if (score >= 60) return '#6366f1'
  if (score >= 40) return '#f59e0b'
  return '#e5e7eb'
}

function registerCanvas(platform: string, el: Element | null) {
  canvasRefs[platform] = el as HTMLCanvasElement | null
}

async function drawSparkline(conn: PlatformConnection) {
  const canvas = canvasRefs[conn.platform]
  if (!canvas) return

  try {
    const { data } = await api.get(`/platforms/${conn.platform}/metrics?days=30`)
    const pts = data.metrics as { date: string; data: Record<string, number> }[]
    if (!pts.length) return

    // Pick the first numeric key as the primary sparkline metric
    const firstKey = Object.keys(pts[0]?.data ?? {}).find(k => typeof pts[0].data[k] === 'number') ?? ''
    const values = pts.map((p: { data: Record<string, number> }) => p.data[firstKey] ?? 0)
    const labels = pts.map((p: { date: string }) => p.date)
    const color = Object.values(PLATFORM_META).find(m => m.label === platformMeta(conn.platform).label)
      ? '#6366f1' : '#6366f1'

    if (chartInstances[conn.platform]) {
      chartInstances[conn.platform]?.destroy()
    }

    chartInstances[conn.platform] = new ChartJS(canvas, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          data: values,
          borderColor: color,
          backgroundColor: color + '18',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 0,
        }],
      },
      options: {
        responsive: false,
        plugins: { legend: { display: false }, tooltip: { enabled: false } },
        scales: { x: { display: false }, y: { display: false } },
        animation: false,
      },
    })
  } catch {
    // sparkline is non-critical
  }
}

async function loadConnected() {
  const { data } = await api.get('/platforms')
  connected.value = data
  await nextTick()
  for (const conn of connected.value) {
    drawSparkline(conn)
  }
}

async function loadResonance() {
  try {
    const { data } = await api.get('/platforms/resonance/map')
    resonanceData.value = data
  } catch { /* ok */ }
}

function openConnect(platform: string) {
  oauthModal.value = platform
}

async function confirmConnect(platform: string) {
  connecting.value = platform
  oauthModal.value = null
  try {
    await api.post(`/platforms/${platform}/connect`, {})
    await loadConnected()
    await loadResonance()
  } finally {
    connecting.value = null
  }
}

async function disconnect(platform: string) {
  await api.delete(`/platforms/${platform}/disconnect`)
  await loadConnected()
  await loadResonance()
}

onMounted(async () => {
  await loadConnected()
  if (connected.value.length > 0) await loadResonance()
})
</script>

<style scoped>
.mb-28 { margin-bottom: 28px; }
.section-label { font-size: .8125rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--text-3); margin-bottom: 12px; display: flex; align-items: center; gap: 10px; }
.section-hint { font-size: .78rem; font-weight: 400; text-transform: none; letter-spacing: 0; }

/* Connected cards */
.connected-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.conn-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; transition: box-shadow .2s; }
.conn-card:hover { box-shadow: var(--shadow-md); }
.conn-top { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.conn-icon-wrap { width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.conn-icon { font-size: 1.3rem; }
.conn-info { flex: 1; min-width: 0; }
.conn-name { font-weight: 600; font-size: .9375rem; color: var(--text); }
.conn-handle { font-size: .8rem; color: var(--text-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.disconnect-btn { margin-left: auto; color: var(--text-3); font-size: .78rem; }
.conn-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px; }
.conn-stat { display: flex; flex-direction: column; align-items: center; background: var(--bg-hover); border-radius: var(--radius-sm); padding: 8px 4px; }
.conn-stat-val { font-size: .9rem; font-weight: 700; color: var(--text); }
.conn-stat-key { font-size: .68rem; color: var(--text-3); text-align: center; margin-top: 2px; }
.conn-chart-area { height: 52px; }
.platform-spark { width: 100%; height: 52px; }

/* Resonance map */
.resonance-insight { display: flex; align-items: flex-start; gap: 10px; background: var(--accent-light); border-radius: var(--radius-sm); padding: 12px 14px; margin-bottom: 20px; font-size: .875rem; color: var(--text-2); line-height: 1.5; }
.resonance-table-wrap { overflow-x: auto; }
.resonance-table { width: 100%; border-collapse: collapse; }
.resonance-table th, .resonance-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); }
.theme-col { width: 200px; }
.platform-col { width: 120px; text-align: center; }
.platform-th-icon { display: block; font-size: 1.2rem; margin-bottom: 2px; }
th { font-size: .78rem; font-weight: 600; color: var(--text-3); text-transform: uppercase; letter-spacing: .06em; text-align: center; }
th.theme-col { text-align: left; }
.theme-cell { vertical-align: top; }
.theme-name { display: block; font-size: .875rem; font-weight: 600; color: var(--text); }
.theme-desc { display: block; font-size: .76rem; color: var(--text-3); margin-top: 2px; max-width: 180px; }
.score-cell { text-align: center; vertical-align: middle; }
.score-bar-wrap { height: 6px; background: var(--bg-hover); border-radius: 99px; overflow: hidden; margin: 0 auto 4px; max-width: 80px; }
.score-bar { height: 100%; border-radius: 99px; transition: width .8s cubic-bezier(.4,0,.2,1); }
.score-num { font-size: .8rem; font-weight: 600; color: var(--text-2); font-variant-numeric: tabular-nums; }

/* Platform grid */
.platform-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }
.platform-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; display: flex; align-items: center; gap: 14px; transition: box-shadow .2s, transform .2s; }
.platform-card:hover:not(.is-coming) { box-shadow: var(--shadow-md); transform: translateY(-2px); }
.platform-card.is-coming { opacity: .55; }
.platform-card.is-connected { border-color: #10b981; }
.platform-icon-wrap { width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.platform-icon-emoji { font-size: 1.3rem; }
.platform-info { flex: 1; min-width: 0; }
.platform-name { font-weight: 600; font-size: .9375rem; color: var(--text); }
.platform-metrics-desc { font-size: .8rem; color: var(--text-3); margin-top: 2px; }
.platform-action { flex-shrink: 0; }
.spinner-sm { display: inline-block; width: 12px; height: 12px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; vertical-align: middle; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,.5); display: flex; align-items: center; justify-content: center; z-index: 200; padding: 16px; }
.modal-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 28px; width: 100%; max-width: 440px; box-shadow: var(--shadow-xl, 0 20px 60px rgba(0,0,0,.25)); }
.modal-header { display: flex; align-items: center; gap: 14px; margin-bottom: 20px; }
.modal-platform-icon { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.6rem; flex-shrink: 0; }
.modal-header h3 { font-size: 1.125rem; font-weight: 700; color: var(--text); }
.modal-sub { font-size: .8125rem; color: var(--text-3); margin-top: 2px; }
.modal-scopes { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 14px; margin-bottom: 20px; display: flex; flex-direction: column; gap: 10px; }
.scope-row { display: flex; align-items: center; gap: 10px; font-size: .875rem; color: var(--text-2); }
.modal-actions { display: flex; justify-content: flex-end; gap: 10px; }
.modal-enter-active, .modal-leave-active { transition: opacity .2s; }
.modal-enter-from, .modal-leave-to { opacity: 0; }

.badge-green { background: #d1fae5; color: #065f46; font-size: .78rem; font-weight: 600; padding: 3px 10px; border-radius: 99px; }
.badge-amber { background: #fef3c7; color: #92400e; font-size: .78rem; font-weight: 600; padding: 3px 10px; border-radius: 99px; }
.dark .badge-green { background: #064e3b; color: #6ee7b7; }
.dark .badge-amber { background: #451a03; color: #fcd34d; }
</style>
