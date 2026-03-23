<template>
  <div class="chart-wrap">
    <Bar :data="chartData" :options="chartOptions" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  BarElement, Tooltip, Legend
} from 'chart.js'
import type { MetricPoint } from '@/types'

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend)

const props = defineProps<{
  data: MetricPoint[]
  color?: string
}>()

const isDark = () => document.documentElement.classList.contains('dark')

const chartData = computed(() => {
  const color = props.color ?? '#6366f1'
  return {
    labels: props.data.map(d => {
      const dt = new Date(d.date)
      return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    }),
    datasets: [{
      label: 'Daily Views',
      data: props.data.map(d => d.daily_views),
      backgroundColor: color + 'cc',
      hoverBackgroundColor: color,
      borderRadius: 4,
      borderSkipped: false,
    }],
  }
})

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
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
      ticks: { color: isDark() ? '#475569' : '#9ca3af', font: { size: 11 }, maxTicksLimit: 8, maxRotation: 0 },
    },
    y: {
      grid: { color: isDark() ? '#1e2130' : '#f3f4f6' },
      border: { display: false },
      ticks: {
        color: isDark() ? '#475569' : '#9ca3af',
        font: { size: 11 },
        callback: (v: number | string) => {
          const n = Number(v)
          if (n >= 1_000) return (n / 1_000).toFixed(0) + 'K'
          return n
        },
      },
    },
  },
}))
</script>

<style scoped>
.chart-wrap { position: relative; width: 100%; height: 220px; }
</style>
