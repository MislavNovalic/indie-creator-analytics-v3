<template>
  <div class="stat-card animate-count" :style="{ animationDelay: delay + 'ms' }">
    <div class="stat-top">
      <span class="stat-label">{{ label }}</span>
      <span class="stat-icon" :style="{ background: iconBg, color: iconColor }">
        <slot name="icon" />
      </span>
    </div>
    <div class="stat-value">{{ displayValue }}</div>
    <div v-if="delta !== undefined" class="stat-delta" :class="delta >= 0 ? 'up' : 'down'">
      {{ delta >= 0 ? '▲' : '▼' }} {{ Math.abs(delta).toFixed(1) }}% vs last period
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'

const props = defineProps<{
  label: string
  value: number
  format?: 'number' | 'compact' | 'percent'
  delta?: number
  delay?: number
  iconBg?: string
  iconColor?: string
}>()

const displayValue = ref('0')

function fmt(v: number) {
  if (props.format === 'compact') {
    if (v >= 1_000_000) return (v / 1_000_000).toFixed(1) + 'M'
    if (v >= 1_000) return (v / 1_000).toFixed(1) + 'K'
    return v.toLocaleString()
  }
  if (props.format === 'percent') return v.toFixed(1) + '%'
  return v.toLocaleString()
}

function animateTo(target: number) {
  const duration = 900
  const start = performance.now()
  const startVal = 0
  const step = (now: number) => {
    const p = Math.min((now - start) / duration, 1)
    const ease = 1 - Math.pow(1 - p, 3)
    displayValue.value = fmt(Math.round(startVal + (target - startVal) * ease))
    if (p < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

onMounted(() => animateTo(props.value))
watch(() => props.value, (v) => animateTo(v))
</script>

<style scoped>
.stat-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 20px;
  box-shadow: var(--shadow); transition: box-shadow .2s, transform .2s;
}
.stat-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }
.stat-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.stat-label { font-size: .78rem; font-weight: 600; color: var(--text-3); text-transform: uppercase; letter-spacing: .06em; }
.stat-icon { width: 34px; height: 34px; border-radius: 8px; display: flex; align-items: center; justify-content: center; }
.stat-value { font-size: 1.875rem; font-weight: 700; color: var(--text); letter-spacing: -.02em; margin-bottom: 6px; }
.stat-delta { font-size: .8125rem; font-weight: 500; }
.stat-delta.up { color: #10b981; }
.stat-delta.down { color: #ef4444; }
</style>
