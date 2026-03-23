<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">
      <div class="page-header">
        <h1>Connect Platforms</h1>
        <p>Multi-platform analytics hub — connect all your creator accounts.</p>
      </div>

      <div class="stub-banner animate-count">
        <div class="stub-icon animate-float">🔗</div>
        <p class="stub-phase">Phase 3</p>
        <h2 class="stub-title">Multi-Platform Connect</h2>
        <p class="stub-desc">
          A plugin-based connector system. Add your Twitch, Substack, Spotify, and more.
          All data unified in a single cross-platform dashboard.
        </p>
      </div>

      <!-- Platform cards -->
      <h2 class="section-h">Supported platforms</h2>
      <div class="platform-grid">
        <div v-for="p in platforms" :key="p.name" class="platform-card animate-count" :style="{ animationDelay: p.delay + 'ms' }">
          <div class="platform-icon" :style="{ background: p.bg }">{{ p.icon }}</div>
          <div class="platform-info">
            <p class="platform-name">{{ p.name }}</p>
            <p class="platform-metrics">{{ p.metrics }}</p>
          </div>
          <span class="badge" :class="p.status === 'Available' ? 'badge-green' : p.status === 'Phase 1' ? 'badge-blue' : 'badge-amber'">
            {{ p.status }}
          </span>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import Sidebar from '@/components/layout/Sidebar.vue'

const platforms = [
  { name: 'YouTube', icon: '▶️', bg: '#fee2e2', metrics: 'Subscribers, views, CTR, watch time', status: 'Phase 1', delay: 0 },
  { name: 'Twitch', icon: '🎮', bg: '#ede9fe', metrics: 'Followers, stream views, clip views', status: 'Phase 3', delay: 60 },
  { name: 'Substack', icon: '✉️', bg: '#d1fae5', metrics: 'Subscribers, open rate, paid ratio', status: 'Phase 3', delay: 120 },
  { name: 'Spotify Podcasts', icon: '🎙️', bg: '#d1fae5', metrics: 'Streams, listeners, followers', status: 'Phase 3', delay: 180 },
  { name: 'Patreon', icon: '🧡', bg: '#fff7ed', metrics: 'Patrons, MRR, tier breakdown', status: 'Planned', delay: 240 },
  { name: 'Instagram', icon: '📸', bg: '#fce7f3', metrics: 'Followers, reach, Reels plays', status: 'Planned', delay: 300 },
  { name: 'TikTok', icon: '🎵', bg: '#f0fdf4', metrics: 'Followers, video views, profile visits', status: 'Planned', delay: 360 },
  { name: 'Ko-fi', icon: '☕', bg: '#fef9c3', metrics: 'Supporters, total raised', status: 'Planned', delay: 420 },
]
</script>

<style scoped>
.stub-banner { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 12px; padding: 40px 32px; border: 2px dashed var(--border); border-radius: var(--radius); background: var(--bg-card); margin-bottom: 28px; }
.stub-icon { font-size: 3rem; }
.stub-phase { font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .1em; color: var(--accent); background: var(--accent-light); padding: 3px 10px; border-radius: 99px; }
.stub-title { font-size: 1.5rem; font-weight: 800; color: var(--text); }
.stub-desc { font-size: .9375rem; color: var(--text-2); max-width: 500px; line-height: 1.6; }
.section-h { font-size: 1rem; font-weight: 600; margin-bottom: 16px; color: var(--text); }
.platform-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }
.platform-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; display: flex; align-items: center; gap: 14px; transition: box-shadow .2s, transform .2s; }
.platform-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }
.platform-icon { width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.3rem; flex-shrink: 0; }
.platform-info { flex: 1; }
.platform-name { font-weight: 600; font-size: .9375rem; color: var(--text); }
.platform-metrics { font-size: .8rem; color: var(--text-3); margin-top: 2px; }
</style>
