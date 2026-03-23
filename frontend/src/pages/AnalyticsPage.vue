<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">
      <div class="page-header">
        <h1>Analytics Engine</h1>
        <p>Advanced metrics, video velocity, CTR, watch time breakdowns.</p>
      </div>

      <div class="stub-banner animate-count">
        <div class="stub-icon animate-float">📈</div>
        <p class="stub-phase">Phase 2</p>
        <h2 class="stub-title">Analytics Engine</h2>
        <p class="stub-desc">
          Deep video performance analytics — watch time heatmaps, CTR funnels,
          view velocity charts, top-10 tables with sparklines, and custom date ranges.
          Multi-channel comparison view included.
        </p>
        <div class="feature-chips">
          <span class="chip">📊 Video velocity charts</span>
          <span class="chip">🎯 CTR & impressions funnel</span>
          <span class="chip">⌚ Watch time breakdown</span>
          <span class="chip">📅 Custom date ranges</span>
          <span class="chip">🔀 Multi-channel compare</span>
          <span class="chip">📤 CSV export</span>
        </div>
        <a href="https://github.com/your-org/indie-creator-analytics/issues" target="_blank" class="btn btn-ghost">
          💬 Vote for features on GitHub
        </a>
      </div>

      <!-- Preview wireframe cards -->
      <div class="preview-grid">
        <div class="preview-card" v-for="n in 4" :key="n">
          <div class="skeleton" style="height:16px;width:40%;margin-bottom:8px" />
          <div class="skeleton" style="height:120px;border-radius:8px" />
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import Sidebar from '@/components/layout/Sidebar.vue'
</script>

<style scoped>
.stub-phase { font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .1em; color: var(--accent); background: var(--accent-light); padding: 3px 10px; border-radius: 99px; margin-bottom: 4px; }
.stub-title { font-size: 1.5rem; font-weight: 800; color: var(--text); }
.stub-desc { font-size: .9375rem; color: var(--text-2); max-width: 520px; line-height: 1.6; }
.stub-banner { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 12px; padding: 52px 32px; border: 2px dashed var(--border); border-radius: var(--radius); background: var(--bg-card); margin-bottom: 24px; }
.stub-icon { font-size: 3rem; }
.feature-chips { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin: 4px 0; }
.chip { font-size: .8125rem; padding: 5px 12px; background: var(--bg-hover); border: 1px solid var(--border); border-radius: 99px; color: var(--text-2); }
.preview-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.preview-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; opacity: .4; }
</style>
