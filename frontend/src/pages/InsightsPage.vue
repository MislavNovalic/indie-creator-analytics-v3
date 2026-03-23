<template>
  <div class="app-shell">
    <Sidebar />
    <main class="main-content">
      <div class="page-header">
        <h1>AI Insights</h1>
        <p>Intelligent trend detection, goal tracking, and content recommendations.</p>
      </div>

      <div class="stub-banner animate-count">
        <div class="stub-icon animate-float">🤖</div>
        <p class="stub-phase">Phase 4</p>
        <h2 class="stub-title">Intelligence Layer</h2>
        <p class="stub-desc">
          Automatic trend detection, best-time-to-post heuristics, goal tracking with projected milestones,
          competitor benchmarking, and optional AI-powered weekly summaries using your own API key.
        </p>
        <div class="feature-chips">
          <span class="chip">🔍 Trend detection</span>
          <span class="chip">⏰ Best time to post</span>
          <span class="chip">🎯 Goal tracking</span>
          <span class="chip">🏆 Competitor benchmarking</span>
          <span class="chip">🤖 AI weekly summary (opt-in)</span>
          <span class="chip">🔔 Custom alert rules</span>
        </div>
      </div>

      <!-- Insight preview cards -->
      <h2 class="section-h">Insight previews</h2>
      <div class="insights-grid">
        <div v-for="ins in insights" :key="ins.title" class="insight-card animate-count" :style="{ animationDelay: ins.delay + 'ms' }">
          <div class="insight-icon">{{ ins.icon }}</div>
          <div>
            <p class="insight-title">{{ ins.title }}</p>
            <p class="insight-desc">{{ ins.desc }}</p>
          </div>
          <span class="badge badge-amber">Coming P4</span>
        </div>
      </div>

      <!-- Goal tracking preview -->
      <h2 class="section-h" style="margin-top:28px">Goal tracking preview</h2>
      <div class="goals-grid">
        <div v-for="g in goals" :key="g.label" class="goal-card animate-count">
          <div class="goal-header">
            <span class="goal-label">{{ g.label }}</span>
            <span class="goal-vals">{{ fmt(g.current) }} / {{ fmt(g.target) }}</span>
          </div>
          <div class="goal-bar-bg">
            <div class="goal-bar-fill" :style="{ width: (g.current / g.target * 100).toFixed(0) + '%', background: g.color }" />
          </div>
          <div class="goal-footer">
            <span>{{ (g.current / g.target * 100).toFixed(0) }}% complete</span>
            <span class="goal-eta">Est. {{ g.eta }}</span>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import Sidebar from '@/components/layout/Sidebar.vue'

function fmt(n: number) {
  if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
  return n.toString()
}

const insights = [
  { icon: '🚀', title: 'Viral candidate detected', desc: 'Your latest video is growing 3× faster than average. Consider cross-posting.', delay: 0 },
  { icon: '📅', title: 'Best time to post', desc: 'Thursdays 3–5 PM UTC get 42% more views in your first 24 hours.', delay: 80 },
  { icon: '📉', title: 'Drop alert', desc: 'Views down 28% week-over-week on your shorts. Possible format fatigue.', delay: 160 },
  { icon: '🏆', title: 'Milestone approaching', desc: 'You\'re 820 subscribers away from 50K. Projected to hit it in 11 days.', delay: 240 },
]

const goals = [
  { label: '100K Subscribers', current: 47200, target: 100000, color: '#6366f1', eta: 'Aug 2026' },
  { label: '10M Total Views', current: 3800000, target: 10000000, color: '#10b981', eta: 'Dec 2026' },
  { label: '200 Videos', current: 142, target: 200, color: '#f59e0b', eta: 'May 2026' },
]
</script>

<style scoped>
.stub-banner { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 12px; padding: 40px 32px; border: 2px dashed var(--border); border-radius: var(--radius); background: var(--bg-card); margin-bottom: 28px; }
.stub-icon { font-size: 3rem; }
.stub-phase { font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .1em; color: var(--accent); background: var(--accent-light); padding: 3px 10px; border-radius: 99px; }
.stub-title { font-size: 1.5rem; font-weight: 800; color: var(--text); }
.stub-desc { font-size: .9375rem; color: var(--text-2); max-width: 520px; line-height: 1.6; }
.feature-chips { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
.chip { font-size: .8125rem; padding: 5px 12px; background: var(--bg-hover); border: 1px solid var(--border); border-radius: 99px; color: var(--text-2); }
.section-h { font-size: 1rem; font-weight: 600; margin-bottom: 16px; color: var(--text); }

.insights-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }
.insight-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; display: flex; align-items: flex-start; gap: 14px; transition: box-shadow .2s; }
.insight-card:hover { box-shadow: var(--shadow-md); }
.insight-icon { font-size: 1.75rem; flex-shrink: 0; }
.insight-title { font-weight: 600; font-size: .9375rem; color: var(--text); margin-bottom: 4px; }
.insight-desc { font-size: .85rem; color: var(--text-2); line-height: 1.5; }

.goals-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }
.goal-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; }
.goal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.goal-label { font-weight: 600; font-size: .9rem; color: var(--text); }
.goal-vals { font-size: .82rem; color: var(--text-3); font-variant-numeric: tabular-nums; }
.goal-bar-bg { height: 8px; background: var(--bg-hover); border-radius: 99px; overflow: hidden; margin-bottom: 8px; }
.goal-bar-fill { height: 100%; border-radius: 99px; transition: width 1s cubic-bezier(.4,0,.2,1); }
.goal-footer { display: flex; justify-content: space-between; font-size: .8rem; color: var(--text-3); }
.goal-eta { font-weight: 500; color: var(--text-2); }
</style>
