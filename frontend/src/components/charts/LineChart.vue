<template>
  <div class="chart-wrap">
    <Line :data="chartData" :options="chartOptions" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS, CategoryScale, LinearScale, PointElement,
  LineElement, Filler, Tooltip, Legend
} from 'chart.js'
import type { MetricPoint } from '@/types'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler, Tooltip, Legend)

const props = defineProps<{
  data: MetricPoint[]
  metric: 'subscribers' | 'daily_views' | 'watch_time_hrs' | 'impressions' | 'ctr'
  color?: string
  label?: string
}>()

const isDark = () => document.documentElement.classList.contains('dark')

const chartData = computed(() => {
  const color = props.color ?? '#6366f1'
  const labels = props.data.map(d => {
    const dt = new Date(d.date)
    return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  })
  const values = props.data.map(d => d[props.metric])

  return {
    labels,
    datasets: [{
      label: props.label ?? props.metric,
      data: values,
      borderColor: color,
      backgroundColor: color + '18',
      borderWidth: 2.5,
      fill: true,
      tension: 0.4,
      pointRadius: 0,
      pointHoverRadius: 5,
      pointHoverBackgroundColor: color,
      pointHoverBorderColor: '#fff',
      pointHoverBorderWidth: 2,
    }],
  }
})

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index' as const, intersect: false },
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: isDark() ? '#1a1d27' : '#fff',
      borderColor: isDark() ? '#2a2d3e' : '#e5e7ef',
      borderWidth: 1,
      titleColor: isDark() ? '#f1f5f9' : '#111827',
      bodyColor: isDark() ? '#94a3b8' : '#6b7280',
      padding: 10,
      cornerRadius: 8,
    },
  },
  scales: {
    x: {
      grid: { display: false },
      border: { display: false },
      ticks: {
        color: isDark() ? '#475569' : '#9ca3af',
        font: { size: 11 },
        maxTicksLimit: 8,
        maxRotation: 0,
      },
    },
    y: {
      grid: { color: isDark() ? '#1e2130' : '#f3f4f6' },
      border: { display: false },
      ticks: {
        color: isDark() ? '#475569' : '#9ca3af',
        font: { size: 11 },
        callback: (v: number | string) => {
          const n = Number(v)
          if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
          if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
          return n
        },
      },
    },
  },
}))
</script>

<style scoped>
.chart-wrap { position: relative; width: 100%; height: 240px; }
</style>
