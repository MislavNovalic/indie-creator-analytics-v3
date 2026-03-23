<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">
      <div class="page-header">
        <button class="btn btn-ghost btn-sm" style="margin-bottom:12px" @click="router.back()">
          <ArrowLeft :size="15" /> Back to channel
        </button>
        <div class="header-row">
          <div>
            <h1>Videos</h1>
            <p v-if="channel">{{ channel.name }} · {{ videos.length }} videos</p>
          </div>
          <div class="search-wrap">
            <Search :size="15" class="search-icon" />
            <input v-model="search" class="input search-input" placeholder="Search videos…" />
          </div>
        </div>
      </div>

      <SpinnerLoader v-if="loading" text="Loading videos…" />

      <div v-else class="card">
        <table class="table">
          <thead>
            <tr>
              <th style="width:45%">Title</th>
              <th class="table-num sortable" @click="sortBy('views')">
                Views <SortIcon field="views" />
              </th>
              <th class="table-num sortable" @click="sortBy('likes')">
                Likes <SortIcon field="likes" />
              </th>
              <th class="table-num sortable" @click="sortBy('comments')">
                Comments <SortIcon field="comments" />
              </th>
              <th class="table-num sortable" @click="sortBy('published_at')">
                Published <SortIcon field="published_at" />
              </th>
              <th style="width:80px">Duration</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(v, i) in filteredVideos"
              :key="v.id"
              class="video-row animate-count"
              :style="{ animationDelay: Math.min(i * 30, 300) + 'ms' }"
            >
              <td>
                <div class="video-title-cell">
                  <div class="video-thumb">▶</div>
                  <div>
                    <p class="video-title">{{ v.title }}</p>
                    <div class="video-tags">
                      <span v-for="t in (v.tags ?? []).slice(0,3)" :key="t" class="tag-chip">{{ t }}</span>
                    </div>
                  </div>
                </div>
              </td>
              <td class="table-num">
                <span class="num-strong">{{ fmt(v.views) }}</span>
              </td>
              <td class="table-num">{{ fmt(v.likes) }}</td>
              <td class="table-num">{{ fmt(v.comments) }}</td>
              <td class="table-num text-muted">{{ fmtDate(v.published_at) }}</td>
              <td class="table-num text-muted">{{ fmtDur(v.duration_secs) }}</td>
            </tr>
            <tr v-if="filteredVideos.length === 0">
              <td colspan="6" style="text-align:center;padding:32px;color:var(--text-3)">No videos found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Search, ChevronUp, ChevronDown, ChevronsUpDown } from 'lucide-vue-next'
import Sidebar from '@/components/layout/Sidebar.vue'
import SpinnerLoader from '@/components/ui/SpinnerLoader.vue'
import api from '@/composables/useApi'
import type { Channel, Video } from '@/types'

const route = useRoute()
const router = useRouter()
const channel = ref<Channel | null>(null)
const videos = ref<Video[]>([])
const loading = ref(true)
const search = ref('')
const sortField = ref<keyof Video>('views')
const sortOrder = ref<'asc' | 'desc'>('desc')

const SortIcon = {
  props: ['field'],
  setup(props: { field: string }) {
    return () => {
      if (sortField.value !== props.field) return null
      return sortOrder.value === 'desc'
        ? { render: () => null } // handled inline
        : { render: () => null }
    }
  },
}

function sortBy(field: keyof Video) {
  if (sortField.value === field) {
    sortOrder.value = sortOrder.value === 'desc' ? 'asc' : 'desc'
  } else {
    sortField.value = field
    sortOrder.value = 'desc'
  }
}

const filteredVideos = computed(() => {
  let list = [...videos.value]
  if (search.value.trim()) {
    const q = search.value.toLowerCase()
    list = list.filter(v => v.title.toLowerCase().includes(q))
  }
  list.sort((a, b) => {
    const av = a[sortField.value] as any
    const bv = b[sortField.value] as any
    if (av == null) return 1
    if (bv == null) return -1
    return sortOrder.value === 'desc' ? (bv > av ? 1 : -1) : (av > bv ? 1 : -1)
  })
  return list
})

function fmt(n: number) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(1) + 'K'
  return n.toLocaleString()
}

function fmtDate(d: string | null) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: '2-digit' })
}

function fmtDur(s: number) {
  const m = Math.floor(s / 60), sec = s % 60
  const h = Math.floor(m / 60), min = m % 60
  if (h > 0) return `${h}:${String(min).padStart(2,'0')}:${String(sec).padStart(2,'0')}`
  return `${min}:${String(sec).padStart(2,'0')}`
}

onMounted(async () => {
  try {
    const [chRes, vidRes] = await Promise.all([
      api.get(`/channels/${route.params.id}`),
      api.get(`/channels/${route.params.id}/videos?sort=views&order=desc`),
    ])
    channel.value = chRes.data
    videos.value = vidRes.data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.header-row { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.search-wrap { position: relative; }
.search-icon { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); color: var(--text-3); }
.search-input { padding-left: 32px; width: 240px; }
.sortable { cursor: pointer; user-select: none; white-space: nowrap; }
.sortable:hover { color: var(--text); }
.video-row { cursor: default; }
.video-title-cell { display: flex; align-items: flex-start; gap: 12px; }
.video-thumb { width: 36px; height: 36px; background: var(--bg-hover); border-radius: 6px; display: flex; align-items: center; justify-content: center; color: var(--text-3); font-size: .75rem; flex-shrink: 0; }
.video-title { font-size: .9rem; font-weight: 500; color: var(--text); line-height: 1.3; margin-bottom: 3px; }
.video-tags { display: flex; gap: 4px; flex-wrap: wrap; }
.tag-chip { font-size: .7rem; padding: 1px 6px; background: var(--bg-hover); border-radius: 4px; color: var(--text-3); }
.num-strong { font-weight: 600; color: var(--text); }
.text-muted { color: var(--text-3); }
</style>
