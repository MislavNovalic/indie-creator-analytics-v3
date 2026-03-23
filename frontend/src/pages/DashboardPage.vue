<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content dash-main">
      <!-- Three.js galaxy background -->
      <ThreeDashBg />

      <div class="dash-body">
      <!-- Header -->
      <div class="page-header">
        <div class="header-row">
          <div>
            <h1>Dashboard</h1>
            <p>Welcome back, {{ auth.user?.display_name ?? 'Creator' }} 👋</p>
          </div>
          <div class="header-meta">
            <span class="last-sync">Last synced: just now</span>
          </div>
        </div>
      </div>

      <SpinnerLoader v-if="loading" text="Loading your channels…" />

      <template v-else>
        <!-- Aggregate stats -->
        <div class="grid-4 mb-24">
          <StatCard label="Total Subscribers" :value="totalSubs" format="compact" :delta="3.2"
            icon-bg="#eef2ff" icon-color="#6366f1" class="stagger-1">
            <template #icon><Users2 :size="18" /></template>
          </StatCard>
          <StatCard label="Total Views" :value="totalViews" format="compact" :delta="7.8"
            icon-bg="#d1fae5" icon-color="#059669" class="stagger-2">
            <template #icon><Eye :size="18" /></template>
          </StatCard>
          <StatCard label="Total Videos" :value="totalVideos" format="number" :delta="1.1"
            icon-bg="#fef3c7" icon-color="#d97706" class="stagger-3">
            <template #icon><PlayCircle :size="18" /></template>
          </StatCard>
          <StatCard label="Channels" :value="channels.length" format="number"
            icon-bg="#fce7f3" icon-color="#db2777" class="stagger-4">
            <template #icon><BarChart2 :size="18" /></template>
          </StatCard>
        </div>

        <!-- Channel cards -->
        <h2 class="section-heading">Your Channels</h2>
        <div class="channels-grid">
          <div
            v-for="(ch, i) in channels"
            :key="ch.id"
            class="channel-card animate-count"
            :style="{ animationDelay: (i * 80) + 'ms' }"
            @click="router.push(`/channels/${ch.id}`)"
          >
            <!-- Color accent strip -->
            <div class="channel-accent" :style="{ background: ch.color }" />

            <div class="channel-card-body">
              <div class="channel-card-header">
                <div class="channel-avatar" :style="{ background: ch.color + '22', color: ch.color }">
                  {{ ch.name[0] }}
                </div>
                <div>
                  <h3 class="channel-card-name">{{ ch.name }}</h3>
                  <span class="channel-handle">{{ ch.handle ?? ch.platform }}</span>
                </div>
                <span class="badge" :class="platformBadge(ch.platform)" style="margin-left:auto">
                  {{ ch.platform }}
                </span>
              </div>

              <p class="channel-desc">{{ ch.description?.slice(0, 90) }}{{ ch.description && ch.description.length > 90 ? '…' : '' }}</p>

              <div class="channel-stats">
                <div class="ch-stat">
                  <span class="ch-stat-val">{{ fmt(ch.subscriber_count) }}</span>
                  <span class="ch-stat-label">Subscribers</span>
                </div>
                <div class="ch-stat">
                  <span class="ch-stat-val">{{ fmt(ch.total_views) }}</span>
                  <span class="ch-stat-label">Total Views</span>
                </div>
                <div class="ch-stat">
                  <span class="ch-stat-val">{{ ch.video_count.toLocaleString() }}</span>
                  <span class="ch-stat-label">Videos</span>
                </div>
              </div>

              <div class="channel-card-footer">
                <span class="badge badge-blue">{{ ch.category ?? 'General' }}</span>
                <span class="view-link">View analytics →</span>
              </div>
            </div>
          </div>
        </div>
      </template>
      </div><!-- /.dash-body -->
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Users2, Eye, PlayCircle, BarChart2 } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import StatCard from '@/components/ui/StatCard.vue'
import SpinnerLoader from '@/components/ui/SpinnerLoader.vue'
import ThreeDashBg from '@/components/ui/ThreeDashBg.vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/composables/useApi'
import type { Channel } from '@/types'

const router = useRouter()
const auth = useAuthStore()
const channels = ref<Channel[]>([])
const loading = ref(true)

const totalSubs  = computed(() => channels.value.reduce((a, c) => a + c.subscriber_count, 0))
const totalViews = computed(() => channels.value.reduce((a, c) => a + c.total_views, 0))
const totalVideos = computed(() => channels.value.reduce((a, c) => a + c.video_count, 0))

function fmt(n: number) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(1) + 'K'
  return n.toLocaleString()
}

function platformBadge(p: string) {
  return p === 'youtube' ? 'badge-red' : p === 'twitch' ? 'badge-purple' : 'badge-blue'
}

onMounted(async () => {
  try {
    const { data } = await api.get('/channels')
    channels.value = data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
/* Galaxy background positioning */
.dash-main { position: relative; overflow: hidden; }
.dash-body  { position: relative; z-index: 1; }

.mb-24 { margin-bottom: 24px; }
.header-row { display: flex; align-items: flex-start; justify-content: space-between; }
.last-sync { font-size: .8125rem; color: var(--text-3); background: var(--bg-hover); padding: 6px 12px; border-radius: 99px; }
.section-heading { font-size: 1rem; font-weight: 600; color: var(--text); margin-bottom: 16px; }

.channels-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 18px; }

.channel-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); overflow: hidden; cursor: pointer;
  transition: box-shadow .2s, transform .2s; position: relative;
}
.channel-card:hover { box-shadow: var(--shadow-md); transform: translateY(-3px); }
.channel-accent { height: 4px; width: 100%; }
.channel-card-body { padding: 20px; }
.channel-card-header { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.channel-avatar {
  width: 42px; height: 42px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.25rem; font-weight: 700; flex-shrink: 0;
}
.channel-card-name { font-size: 1rem; font-weight: 700; color: var(--text); line-height: 1.2; }
.channel-handle { font-size: .8rem; color: var(--text-3); }
.channel-desc { font-size: .875rem; color: var(--text-2); margin-bottom: 16px; line-height: 1.5; min-height: 40px; }

.channel-stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 16px; }
.ch-stat { text-align: center; padding: 10px 6px; background: var(--bg); border-radius: var(--radius-sm); }
.ch-stat-val { display: block; font-size: 1.0625rem; font-weight: 700; color: var(--text); }
.ch-stat-label { font-size: .72rem; color: var(--text-3); text-transform: uppercase; letter-spacing: .04em; }

.channel-card-footer { display: flex; align-items: center; justify-content: space-between; }
.view-link { font-size: .8125rem; font-weight: 500; color: var(--accent); }
</style>
