<template>
  <div class="auth-shell">
    <!-- Three.js particle network background -->
    <ThreeLoginBg />

    <!-- Soft colour blobs layered above canvas -->
    <div class="blob blob-1" />
    <div class="blob blob-2" />
    <div class="blob blob-3" />

    <div class="auth-card animate-count">
      <!-- Logo -->
      <div class="auth-logo">
        <span class="auth-logo-icon animate-float">📊</span>
        <h1 class="auth-title">CreatorHub</h1>
        <p class="auth-sub">Your analytics, your data</p>
      </div>

      <transition name="fade" mode="out-in">
        <div v-if="error" class="error-box">{{ error }}</div>
      </transition>

      <form @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <label for="email">Email</label>
          <input id="email" v-model="email" type="email" class="input"
            placeholder="you@example.com" required autocomplete="email" />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <div class="pass-wrap">
            <input id="password" v-model="password" :type="showPass ? 'text' : 'password'"
              class="input" placeholder="••••••••" required autocomplete="current-password" />
            <button type="button" class="pass-toggle" @click="showPass = !showPass">
              <Eye v-if="!showPass" :size="16" />
              <EyeOff v-else :size="16" />
            </button>
          </div>
        </div>

        <button type="submit" class="btn btn-primary btn-full" :disabled="loading">
          <span v-if="loading" class="spin-sm" />
          <span>{{ loading ? 'Signing in…' : 'Sign in' }}</span>
        </button>
      </form>

      <!-- Demo shortcut -->
      <div class="divider"><span>or</span></div>
      <button class="btn btn-ghost btn-full demo-btn" @click="fillDemo">
        🚀 Fill demo credentials
      </button>

      <p class="auth-footer">
        No account?
        <router-link to="/register" class="auth-link">Create one free</router-link>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Eye, EyeOff } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import ThreeLoginBg from '@/components/ui/ThreeLoginBg.vue'

const router = useRouter()
const auth = useAuthStore()

const email = ref('')
const password = ref('')
const showPass = ref(false)
const loading = ref(false)
const error = ref('')

function fillDemo() {
  email.value = 'demo@example.com'
  password.value = 'demo1234'
}

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(email.value, password.value)
    router.push('/dashboard')
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-shell {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: var(--bg); position: relative; overflow: hidden; padding: 24px;
}

/* Animated gradient blobs — sit above the Three.js canvas */
.blob {
  position: absolute; border-radius: 50%; filter: blur(80px); opacity: .35;
  animation: float-blob 8s ease-in-out infinite; z-index: 1;
}
.blob-1 { width: 400px; height: 400px; background: #6366f1; top: -100px; left: -100px; animation-delay: 0s; }
.blob-2 { width: 300px; height: 300px; background: #ec4899; bottom: -80px; right: -60px; animation-delay: -3s; }
.blob-3 { width: 250px; height: 250px; background: #3b82f6; top: 40%; right: 20%; animation-delay: -5s; }
@keyframes float-blob { 0%,100% { transform: translate(0,0) scale(1); } 33% { transform: translate(20px,-20px) scale(1.05); } 66% { transform: translate(-15px,10px) scale(.95); } }

.auth-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 20px; padding: 40px; width: 100%; max-width: 400px;
  box-shadow: 0 20px 60px rgba(0,0,0,.12); position: relative; z-index: 2;
}
.dark .auth-card { box-shadow: 0 20px 60px rgba(0,0,0,.5); }

.auth-logo { text-align: center; margin-bottom: 28px; }
.auth-logo-icon { font-size: 2.5rem; display: block; margin-bottom: 10px; }
.auth-title { font-size: 1.5rem; font-weight: 800; color: var(--text); margin-bottom: 4px; }
.auth-sub { font-size: .9rem; color: var(--text-3); }

.error-box {
  background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5;
  border-radius: var(--radius-sm); padding: 10px 14px;
  font-size: .875rem; margin-bottom: 16px;
}
.dark .error-box { background: #450a0a; color: #fca5a5; border-color: #7f1d1d; }

.auth-form { display: flex; flex-direction: column; gap: 16px; }
.form-group { display: flex; flex-direction: column; gap: 5px; }

.pass-wrap { position: relative; }
.pass-wrap .input { padding-right: 40px; }
.pass-toggle {
  position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
  background: none; border: none; cursor: pointer; color: var(--text-3); padding: 4px;
}
.pass-toggle:hover { color: var(--text); }

.btn-full { width: 100%; justify-content: center; margin-top: 4px; padding: 11px; font-size: .9375rem; }
.spin-sm { width: 16px; height: 16px; border: 2px solid rgba(255,255,255,.4); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.divider { display: flex; align-items: center; gap: 12px; margin: 16px 0; color: var(--text-3); font-size: .8rem; }
.divider::before, .divider::after { content: ''; flex: 1; height: 1px; background: var(--border); }

.demo-btn { font-size: .9rem; }
.auth-footer { text-align: center; margin-top: 20px; font-size: .875rem; color: var(--text-3); }
.auth-link { color: var(--accent); font-weight: 500; text-decoration: none; }
.auth-link:hover { text-decoration: underline; }
</style>
