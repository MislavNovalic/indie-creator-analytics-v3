import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/login', component: () => import('@/pages/LoginPage.vue'), meta: { public: true } },
    { path: '/register', component: () => import('@/pages/RegisterPage.vue'), meta: { public: true } },
    { path: '/dashboard', component: () => import('@/pages/DashboardPage.vue') },
    { path: '/channels/:id', component: () => import('@/pages/ChannelPage.vue') },
    { path: '/channels/:id/videos', component: () => import('@/pages/VideosPage.vue') },
    // Phase 2 stub
    { path: '/analytics', component: () => import('@/pages/AnalyticsPage.vue') },
    // Phase 3 stub
    { path: '/connect', component: () => import('@/pages/ConnectPage.vue') },
    // Phase 4 stub
    { path: '/insights', component: () => import('@/pages/InsightsPage.vue') },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isLoggedIn()) return '/login'
})

export default router
