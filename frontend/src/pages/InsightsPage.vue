<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">

      <div class="page-header">
        <div class="header-row">
          <div>
            <h1>Creative Intelligence</h1>
            <p>AI-powered analysis of your channel momentum, content gaps, and growth goals.</p>
          </div>
          <select class="select-input" v-model="selectedChannelId" @change="loadAll">
            <option v-for="ch in channels" :key="ch.id" :value="ch.id">{{ ch.name }}</option>
          </select>
        </div>
      </div>

      <SpinnerLoader v-if="loading" text="Loading insights…" />

      <template v-else>

        <!-- ── ROW 1: Anomaly feed + Goals ─────────────────────────────── -->
        <div class="insights-top-row mb-24">

          <!-- Anomaly feed -->
          <div class="card anomaly-card">
            <div class="card-hdr">
              <h3>Live Signal Feed</h3>
              <p class="card-sub">Anomalies detected from your last 14 days</p>
            </div>
            <div v-if="anomalies.length === 0" class="empty-state">
              <Activity :size="28" style="opacity:.3" />
              <p>No anomalies detected — your channel is performing normally.</p>
            </div>
            <div v-else class="anomaly-list">
              <div v-for="a in anomalies" :key="a.title" class="anomaly-item" :class="`sev-${a.severity}`">
                <div class="anomaly-icon">{{ anomalyIcon(a.type) }}</div>
                <div class="anomaly-body">
                  <div class="anomaly-row-top">
                    <span class="anomaly-title">{{ a.title }}</span>
                    <span class="anomaly-pct" :class="a.change_pct >= 0 ? 'pct-up' : 'pct-down'">
                      {{ a.change_pct >= 0 ? '+' : '' }}{{ a.change_pct.toFixed(1) }}%
                    </span>
                  </div>
                  <p class="anomaly-desc">{{ a.description }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Goal tracker -->
          <div class="card goals-card">
            <div class="card-hdr" style="display:flex;justify-content:space-between;align-items:flex-start">
              <div>
                <h3>Goal Tracker</h3>
                <p class="card-sub">Creator milestones with AI-projected ETAs</p>
              </div>
              <button class="btn btn-sm" @click="showGoalForm = true" style="flex-shrink:0">
                <Plus :size="13" /> Add Goal
              </button>
            </div>
            <div v-if="goals.length === 0" class="empty-state">
              <Target :size="28" style="opacity:.3" />
              <p>No goals yet. Add your first milestone.</p>
            </div>
            <div class="goals-list">
              <div v-for="g in goals" :key="g.id" class="goal-item">
                <div class="goal-top">
                  <span class="goal-label">{{ g.label }}</span>
                  <div class="goal-top-right">
                    <span class="goal-vals">{{ fmtNum(g.current_value) }} / {{ fmtNum(g.target_value) }}</span>
                    <button class="icon-btn" @click="deleteGoal(g.id)"><X :size="12" /></button>
                  </div>
                </div>
                <div class="goal-bar-bg">
                  <div class="goal-bar-fill" :style="{ width: Math.min(100, g.current_value / g.target_value * 100).toFixed(1) + '%', background: g.color }" />
                </div>
                <div class="goal-foot">
                  <span>{{ (g.current_value / g.target_value * 100).toFixed(0) }}% complete</span>
                  <span v-if="g.eta" class="goal-eta">Est. {{ g.eta }}</span>
                  <span v-if="g.is_completed" class="goal-done">Achieved!</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ── ROW 2: AI Weekly Brief ─────────────────────────────────── -->
        <div class="section-label">AI Narrative Brief
          <span class="section-hint">An analyst-style written summary of your channel's week</span>
        </div>
        <div class="card mb-24 brief-card">
          <div class="brief-header">
            <div class="brief-title-row">
              <div class="brief-badge" :class="briefData?.generated_by === 'claude' ? 'bb-claude' : 'bb-heuristic'">
                <Bot :size="13" />
                {{ briefData?.generated_by === 'claude' ? 'Claude AI' : 'Rule-based' }}
              </div>
              <span v-if="briefData" class="brief-period">{{ briefData.period }}</span>
            </div>
            <button class="btn btn-sm" @click="generateBrief" :disabled="briefLoading">
              <template v-if="briefLoading"><span class="spinner-sm" /> Generating…</template>
              <template v-else><Wand2 :size="13" /> Generate Brief</template>
            </button>
          </div>

          <div v-if="briefLoading" class="brief-skeleton">
            <div class="skeleton" style="height:14px;width:90%;margin-bottom:10px;border-radius:4px" />
            <div class="skeleton" style="height:14px;width:75%;margin-bottom:10px;border-radius:4px" />
            <div class="skeleton" style="height:14px;width:85%;margin-bottom:10px;border-radius:4px" />
            <div class="skeleton" style="height:14px;width:60%;border-radius:4px" />
          </div>
          <div v-else-if="briefData" class="brief-text">
            <p v-for="(para, i) in briefParagraphs" :key="i" class="brief-para">{{ para }}</p>
          </div>
          <div v-else class="empty-state" style="padding:32px 0">
            <Wand2 :size="28" style="opacity:.3" />
            <p>Click "Generate Brief" to get your weekly narrative.</p>
          </div>
        </div>

        <!-- ── ROW 3: Content Gap Radar ───────────────────────────────── -->
        <div class="section-label">Content Gap Radar
          <span class="section-hint">Topics your audience wants that you haven't covered yet</span>
        </div>
        <div class="card mb-24">
          <div class="gaps-header">
            <button class="btn btn-sm" @click="loadGaps" :disabled="gapsLoading">
              <template v-if="gapsLoading"><span class="spinner-sm" /> Analyzing…</template>
              <template v-else><Search :size="13" /> Analyze Gaps</template>
            </button>
            <span v-if="gapsData" class="gaps-source">
              {{ gapsData.generated_by === 'claude' ? '✨ Claude analysis' : '🔍 Heuristic analysis' }}
            </span>
          </div>

          <div v-if="gapsLoading" class="gaps-skeleton">
            <div v-for="n in 5" :key="n" class="gap-skeleton-row">
              <div class="skeleton" style="height:12px;width:30%;border-radius:4px;margin-bottom:6px" />
              <div class="skeleton" style="height:10px;width:80%;border-radius:4px" />
            </div>
          </div>

          <div v-else-if="gapsData" class="gaps-grid">
            <div v-for="gap in gapsData.gaps" :key="gap.topic" class="gap-card">
              <div class="gap-top">
                <span class="gap-topic">{{ gap.topic }}</span>
                <span class="demand-badge" :class="`demand-${gap.estimated_demand.toLowerCase()}`">
                  {{ gap.estimated_demand }}
                </span>
              </div>
              <p class="gap-reasoning">{{ gap.reasoning }}</p>
              <p class="gap-related">Adjacent to: <em>{{ gap.related_to }}</em></p>
            </div>
          </div>

          <div v-else class="empty-state" style="padding:32px 0">
            <Search :size="28" style="opacity:.3" />
            <p>Click "Analyze Gaps" to find untapped content opportunities.</p>
          </div>
        </div>

      </template>

      <!-- ── Add Goal Modal ─────────────────────────────────────────────── -->
      <Transition name="modal">
        <div v-if="showGoalForm" class="modal-overlay" @click.self="showGoalForm = false">
          <div class="modal-card">
            <h3 class="modal-title">New Goal</h3>
            <div class="form-row">
              <label>Label</label>
              <input v-model="newGoal.label" class="form-input" placeholder="100K Subscribers" />
            </div>
            <div class="form-row">
              <label>Metric</label>
              <select v-model="newGoal.metric" class="form-input">
                <option value="subscriber_count">Subscribers</option>
                <option value="total_views">Total Views</option>
                <option value="video_count">Videos Published</option>
              </select>
            </div>
            <div class="form-row-2">
              <div class="form-row">
                <label>Current Value</label>
                <input v-model.number="newGoal.current_value" type="number" class="form-input" />
              </div>
              <div class="form-row">
                <label>Target Value</label>
                <input v-model.number="newGoal.target_value" type="number" class="form-input" />
              </div>
            </div>
            <div class="form-row">
              <label>Color</label>
              <div class="color-options">
                <button v-for="c in goalColors" :key="c"
                  class="color-swatch" :class="{ active: newGoal.color === c }"
                  :style="{ background: c }"
                  @click="newGoal.color = c" />
              </div>
            </div>
            <div class="modal-actions">
              <button class="btn btn-ghost" @click="showGoalForm = false">Cancel</button>
              <button class="btn btn-primary" @click="createGoal" :disabled="!newGoal.label || !newGoal.target_value">
                Create Goal
              </button>
            </div>
          </div>
        </div>
      </Transition>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Activity, Plus, Target, X, Bot, Wand2, Search } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import SpinnerLoader from '@/components/ui/SpinnerLoader.vue'
import api from '@/composables/useApi'
import type { Channel, AnomalyItem, Goal, WeeklyBriefResponse, ContentGap } from '@/types'

interface ContentGapsResponse {
  channel_id: string
  gaps: ContentGap[]
  generated_by: string
}

const channels = ref<Channel[]>([])
const selectedChannelId = ref('')
const loading = ref(true)

const anomalies = ref<AnomalyItem[]>([])
const goals = ref<Goal[]>([])
const briefData = ref<WeeklyBriefResponse | null>(null)
const briefLoading = ref(false)
const gapsData = ref<ContentGapsResponse | null>(null)
const gapsLoading = ref(false)

const showGoalForm = ref(false)
const goalColors = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#ec4899', '#06b6d4']
const newGoal = ref({ label: '', metric: 'subscriber_count', current_value: 0, target_value: 0, color: '#6366f1' })

function fmtNum(n: number): string {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
  return n.toFixed(0)
}

function anomalyIcon(type: string): string {
  const icons: Record<string, string> = { surge: '🚀', drop: '📉', ctr_drop: '🎯', milestone: '🏆' }
  return icons[type] ?? '📊'
}

const briefParagraphs = computed(() => {
  if (!briefData.value?.brief) return []
  return briefData.value.brief.split('\n').filter(p => p.trim().length > 0)
})

async function loadAnomalies() {
  if (!selectedChannelId.value) return
  try {
    const { data } = await api.get(`/insights/anomalies/${selectedChannelId.value}`)
    anomalies.value = data.anomalies
  } catch { anomalies.value = [] }
}

async function loadGoals() {
  const { data } = await api.get('/insights/goals')
  goals.value = data
}

async function generateBrief() {
  if (!selectedChannelId.value) return
  briefLoading.value = true
  try {
    const { data } = await api.post(`/insights/brief/${selectedChannelId.value}`, {})
    briefData.value = data
  } finally {
    briefLoading.value = false
  }
}

async function loadGaps() {
  if (!selectedChannelId.value) return
  gapsLoading.value = true
  try {
    const { data } = await api.get(`/insights/content-gaps/${selectedChannelId.value}`)
    gapsData.value = data
  } finally {
    gapsLoading.value = false
  }
}

async function createGoal() {
  await api.post('/insights/goals', {
    ...newGoal.value,
    channel_id: selectedChannelId.value || null,
  })
  await loadGoals()
  showGoalForm.value = false
  newGoal.value = { label: '', metric: 'subscriber_count', current_value: 0, target_value: 0, color: '#6366f1' }
}

async function deleteGoal(id: string) {
  await api.delete(`/insights/goals/${id}`)
  await loadGoals()
}

async function loadAll() {
  await Promise.all([loadAnomalies(), loadGoals()])
}

onMounted(async () => {
  try {
    const { data } = await api.get('/channels')
    channels.value = data
    if (channels.value.length) {
      selectedChannelId.value = channels.value[0].id
      await loadAll()
    }
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.header-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }
.select-input { padding: 7px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border); background: var(--bg-card); color: var(--text); font-size: .875rem; cursor: pointer; }
.mb-24 { margin-bottom: 24px; }
.section-label { font-size: .8125rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--text-3); margin-bottom: 12px; display: flex; align-items: center; gap: 10px; }
.section-hint { font-size: .78rem; font-weight: 400; text-transform: none; letter-spacing: 0; }

/* Top row */
.insights-top-row { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.card-hdr { margin-bottom: 16px; }
.card-hdr h3 { font-size: 1rem; font-weight: 700; color: var(--text); }
.card-sub { font-size: .8125rem; color: var(--text-3); margin-top: 2px; }

/* Anomaly feed */
.anomaly-card { padding: 20px; }
.anomaly-list { display: flex; flex-direction: column; gap: 10px; }
.anomaly-item { display: flex; gap: 12px; padding: 12px; border-radius: var(--radius-sm); border-left: 3px solid transparent; }
.sev-info { background: #eff6ff; border-left-color: #3b82f6; }
.sev-warning { background: #fffbeb; border-left-color: #f59e0b; }
.sev-critical { background: #fef2f2; border-left-color: #ef4444; }
.dark .sev-info { background: #1e3a5f22; border-left-color: #60a5fa; }
.dark .sev-warning { background: #451a0322; border-left-color: #fcd34d; }
.dark .sev-critical { background: #450a0a22; border-left-color: #f87171; }
.anomaly-icon { font-size: 1.5rem; flex-shrink: 0; }
.anomaly-body { flex: 1; }
.anomaly-row-top { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.anomaly-title { font-size: .875rem; font-weight: 600; color: var(--text); }
.anomaly-pct { font-size: .8rem; font-weight: 700; margin-left: auto; }
.pct-up { color: #10b981; }
.pct-down { color: #ef4444; }
.anomaly-desc { font-size: .82rem; color: var(--text-2); line-height: 1.5; }

/* Goals */
.goals-card { padding: 20px; }
.goals-list { display: flex; flex-direction: column; gap: 14px; }
.goal-item { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 14px; }
.goal-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; gap: 8px; }
.goal-top-right { display: flex; align-items: center; gap: 8px; }
.goal-label { font-size: .875rem; font-weight: 600; color: var(--text); }
.goal-vals { font-size: .8rem; color: var(--text-3); font-variant-numeric: tabular-nums; }
.icon-btn { background: none; border: none; cursor: pointer; color: var(--text-3); padding: 2px; border-radius: 4px; display: flex; align-items: center; }
.icon-btn:hover { color: var(--red, #ef4444); background: #fee2e2; }
.goal-bar-bg { height: 7px; background: var(--border); border-radius: 99px; overflow: hidden; margin-bottom: 6px; }
.goal-bar-fill { height: 100%; border-radius: 99px; transition: width 1s cubic-bezier(.4,0,.2,1); }
.goal-foot { display: flex; justify-content: space-between; font-size: .78rem; color: var(--text-3); }
.goal-eta { font-weight: 500; color: var(--text-2); }
.goal-done { color: #10b981; font-weight: 600; }

/* Brief */
.brief-card { padding: 20px; }
.brief-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }
.brief-title-row { display: flex; align-items: center; gap: 10px; }
.brief-badge { display: inline-flex; align-items: center; gap: 5px; font-size: .78rem; font-weight: 600; padding: 4px 10px; border-radius: 99px; }
.bb-claude { background: #ede9fe; color: #6d28d9; }
.bb-heuristic { background: var(--bg-hover); color: var(--text-3); }
.dark .bb-claude { background: #2e1065; color: #c4b5fd; }
.brief-period { font-size: .8125rem; color: var(--text-3); }
.brief-skeleton { padding: 8px 0; }
.brief-text { }
.brief-para { font-size: .9375rem; color: var(--text-2); line-height: 1.75; margin-bottom: 14px; }
.brief-para:last-child { margin-bottom: 0; }

/* Gaps */
.gaps-header { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; }
.gaps-source { font-size: .8125rem; color: var(--text-3); }
.gaps-skeleton { display: flex; flex-direction: column; gap: 16px; }
.gap-skeleton-row { padding: 12px; background: var(--bg-hover); border-radius: var(--radius-sm); }
.gaps-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }
.gap-card { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 16px; border: 1px solid var(--border); transition: box-shadow .2s; }
.gap-card:hover { box-shadow: var(--shadow-md); }
.gap-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
.gap-topic { font-size: .9rem; font-weight: 700; color: var(--text); line-height: 1.3; flex: 1; }
.demand-badge { font-size: .7rem; font-weight: 700; padding: 2px 8px; border-radius: 99px; flex-shrink: 0; }
.demand-high { background: #d1fae5; color: #065f46; }
.demand-medium { background: #fef3c7; color: #92400e; }
.demand-niche { background: #eef2ff; color: #4338ca; }
.dark .demand-high { background: #064e3b; color: #6ee7b7; }
.dark .demand-medium { background: #451a03; color: #fcd34d; }
.dark .demand-niche { background: #1e1b4b; color: #a5b4fc; }
.gap-reasoning { font-size: .82rem; color: var(--text-2); line-height: 1.5; margin-bottom: 8px; }
.gap-related { font-size: .76rem; color: var(--text-3); }
.gap-related em { font-style: normal; color: var(--accent); }

/* Goal form modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,.5); display: flex; align-items: center; justify-content: center; z-index: 200; padding: 16px; }
.modal-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 28px; width: 100%; max-width: 440px; box-shadow: 0 20px 60px rgba(0,0,0,.25); }
.modal-title { font-size: 1.125rem; font-weight: 700; color: var(--text); margin-bottom: 20px; }
.form-row { display: flex; flex-direction: column; gap: 6px; margin-bottom: 14px; }
.form-row label { font-size: .8125rem; font-weight: 600; color: var(--text-2); }
.form-input { padding: 8px 10px; border-radius: var(--radius-sm); border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: .875rem; }
.form-row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.color-options { display: flex; gap: 8px; }
.color-swatch { width: 24px; height: 24px; border-radius: 50%; border: 2px solid transparent; cursor: pointer; transition: transform .15s; }
.color-swatch:hover { transform: scale(1.15); }
.color-swatch.active { border-color: var(--text); transform: scale(1.15); }
.modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px; }
.spinner-sm { display: inline-block; width: 12px; height: 12px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; vertical-align: middle; }
@keyframes spin { to { transform: rotate(360deg); } }
.modal-enter-active, .modal-leave-active { transition: opacity .2s; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.empty-state { display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 24px 0; color: var(--text-3); font-size: .875rem; }
</style>
