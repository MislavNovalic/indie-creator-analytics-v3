<template>
  <aside class="sidebar">
    <!-- Logo -->
    <div class="sidebar-logo">
      <span class="logo-icon">📊</span>
      <span class="logo-text">CreatorHub</span>
    </div>

    <!-- Nav links -->
    <nav class="sidebar-nav">
      <router-link to="/dashboard" class="nav-item" active-class="active">
        <LayoutDashboard :size="18" /> Dashboard
      </router-link>
      <router-link to="/analytics" class="nav-item" active-class="active">
        <TrendingUp :size="18" /> Analytics
        <span class="phase-badge">P2</span>
      </router-link>
      <router-link to="/connect" class="nav-item" active-class="active">
        <Share2 :size="18" /> Connect
        <span class="phase-badge">P3</span>
      </router-link>
      <router-link to="/insights" class="nav-item" active-class="active">
        <Sparkles :size="18" /> Insights
        <span class="phase-badge">P4</span>
      </router-link>
    </nav>

    <!-- Channels list -->
    <div class="sidebar-section">
      <p class="section-title">Channels</p>
      <div v-if="loading" class="channel-skeletons">
        <div class="skeleton" style="height:32px;border-radius:8px;margin-bottom:4px;" v-for="n in 3" :key="n" />
      </div>
      <template v-else>
        <router-link
          v-for="ch in channels"
          :key="ch.id"
          :to="`/channels/${ch.id}`"
          class="channel-item"
          active-class="active"
        >
          <span class="channel-dot" :style="{ background: ch.color }" />
          <span class="channel-name">{{ ch.name }}</span>
        </router-link>
      </template>
    </div>

    <!-- Bottom bar -->
    <div class="sidebar-bottom">
      <button class="theme-toggle" @click="theme.toggle()" :title="theme.isDark ? 'Light mode' : 'Dark mode'">
        <Sun v-if="theme.isDark" :size="16" />
        <Moon v-else :size="16" />
        <span>{{ theme.isDark ? 'Light mode' : 'Dark mode' }}</span>
      </button>
      <button class="logout-btn" @click="handleLogout">
        <LogOut :size="16" />
      </button>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { LayoutDashboard, TrendingUp, Share2, Sparkles, Sun, Moon, LogOut } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import api from '@/composables/useApi'
import type { Channel } from '@/types'

const router = useRouter()
const auth = useAuthStore()
const theme = useThemeStore()
const channels = ref<Channel[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    const { data } = await api.get('/channels')
    channels.value = data
  } finally {
    loading.value = false
  }
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.sidebar {
  position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-w);
  background: var(--bg-sidebar); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; padding: 0; z-index: 50;
  transition: background .2s;
}
.sidebar-logo {
  display: flex; align-items: center; gap: 10px;
  padding: 20px 20px 16px; border-bottom: 1px solid var(--border);
}
.logo-icon { font-size: 1.5rem; }
.logo-text { font-size: 1.0625rem; font-weight: 700; color: var(--text); }

.sidebar-nav { padding: 12px 10px 4px; display: flex; flex-direction: column; gap: 2px; }
.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 9px 10px; border-radius: var(--radius-sm);
  font-size: .9rem; font-weight: 500; color: var(--text-2);
  text-decoration: none; transition: all .15s; position: relative;
}
.nav-item:hover { background: var(--bg-hover); color: var(--text); }
.nav-item.active { background: var(--accent-light); color: var(--accent); }

.phase-badge {
  margin-left: auto; font-size: .7rem; font-weight: 700;
  background: var(--border); color: var(--text-3);
  border-radius: 4px; padding: 1px 5px;
}

.sidebar-section { padding: 16px 10px 0; flex: 1; overflow-y: auto; }
.section-title { font-size: .72rem; font-weight: 700; color: var(--text-3); text-transform: uppercase; letter-spacing: .07em; padding: 0 8px; margin-bottom: 6px; }

.channel-item {
  display: flex; align-items: center; gap: 9px;
  padding: 8px 10px; border-radius: var(--radius-sm);
  font-size: .875rem; color: var(--text-2);
  text-decoration: none; transition: all .15s; cursor: pointer;
}
.channel-item:hover { background: var(--bg-hover); color: var(--text); }
.channel-item.active { background: var(--bg-hover); color: var(--text); font-weight: 500; }
.channel-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.sidebar-bottom {
  padding: 12px 10px; border-top: 1px solid var(--border);
  display: flex; align-items: center; gap: 6px;
}
.theme-toggle {
  flex: 1; display: flex; align-items: center; gap: 8px;
  padding: 8px 10px; border-radius: var(--radius-sm);
  background: transparent; border: none; cursor: pointer;
  color: var(--text-2); font-size: .875rem; font-weight: 500;
  transition: all .15s;
}
.theme-toggle:hover { background: var(--bg-hover); color: var(--text); }
.logout-btn {
  padding: 8px; border-radius: var(--radius-sm);
  background: transparent; border: none; cursor: pointer;
  color: var(--text-3); transition: all .15s;
}
.logout-btn:hover { background: #fee2e2; color: var(--red); }
</style>
