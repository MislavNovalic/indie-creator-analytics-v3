<template>
  <div class="spinner-wrap">
    <div class="spinner" :style="{ width: size + 'px', height: size + 'px' }" />
    <p v-if="text" class="spinner-text">{{ text }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{ size?: number; text?: string }>()
</script>

<style scoped>
.spinner-wrap { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 32px; }
.spinner {
  border: 3px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin .7s linear infinite;
}
.spinner-text { font-size: .875rem; color: var(--text-3); }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
