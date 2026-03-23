<template>
  <div class="auth-shell">
    <div class="blob blob-1" />
    <div class="blob blob-2" />

    <div class="auth-card animate-count">
      <div class="auth-logo">
        <span class="auth-logo-icon animate-float">📊</span>
        <h1 class="auth-title">Create account</h1>
        <p class="auth-sub">Self-hosted analytics for creators</p>
      </div>

      <transition name="fade" mode="out-in">
        <div v-if="error" class="error-box">{{ error }}</div>
      </transition>

      <form @submit.prevent="handleRegister" class="auth-form">
        <div class="form-group">
          <label>Display name</label>
          <input v-model="displayName" type="text" class="input" placeholder="Alex Creator" />
        </div>
        <div class="form-group">
          <label>Email</label>
          <input v-model="email" type="email" class="input" placeholder="you@example.com" required />
        </div>
        <div class="form-group">
          <label>Password</label>
          <input v-model="password" type="password" class="input" placeholder="min. 8 characters" required minlength="8" />
        </div>
        <button type="submit" class="btn btn-primary btn-full" :disabled="loading">
          <span v-if="loading" class="spin-sm" />
          {{ loading ? 'Creating…' : 'Create account' }}
        </button>
      </form>

      <p class="auth-footer">
        Already have an account?
        <router-link to="/login" class="auth-link">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const email = ref('')
const password = ref('')
const displayName = ref('')
const loading = ref(false)
const error = ref('')

async function handleRegister() {
  error.value = ''
  loading.value = true
  try {
    await auth.register(email.value, password.value, displayName.value || undefined)
    router.push('/dashboard')
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'Registration failed.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-shell { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: var(--bg); position: relative; overflow: hidden; padding: 24px; }
.blob { position: absolute; border-radius: 50%; filter: blur(80px); opacity: .3; animation: float-blob 9s ease-in-out infinite; }
.blob-1 { width: 350px; height: 350px; background: #6366f1; top: -80px; right: -80px; }
.blob-2 { width: 280px; height: 280px; background: #10b981; bottom: -60px; left: -40px; animation-delay: -4s; }
@keyframes float-blob { 0%,100% { transform: translate(0,0); } 50% { transform: translate(15px,-15px); } }
.auth-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: 20px; padding: 40px; width: 100%; max-width: 400px; box-shadow: 0 20px 60px rgba(0,0,0,.12); position: relative; z-index: 1; }
.auth-logo { text-align: center; margin-bottom: 28px; }
.auth-logo-icon { font-size: 2.5rem; display: block; margin-bottom: 10px; }
.auth-title { font-size: 1.5rem; font-weight: 800; color: var(--text); margin-bottom: 4px; }
.auth-sub { font-size: .9rem; color: var(--text-3); }
.error-box { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; border-radius: var(--radius-sm); padding: 10px 14px; font-size: .875rem; margin-bottom: 16px; }
.dark .error-box { background: #450a0a; color: #fca5a5; border-color: #7f1d1d; }
.auth-form { display: flex; flex-direction: column; gap: 16px; }
.form-group { display: flex; flex-direction: column; gap: 5px; }
.btn-full { width: 100%; justify-content: center; padding: 11px; font-size: .9375rem; margin-top: 4px; }
.spin-sm { width: 16px; height: 16px; border: 2px solid rgba(255,255,255,.4); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; display: inline-block; }
@keyframes spin { to { transform: rotate(360deg); } }
.auth-footer { text-align: center; margin-top: 20px; font-size: .875rem; color: var(--text-3); }
.auth-link { color: var(--accent); font-weight: 500; text-decoration: none; }
.auth-link:hover { text-decoration: underline; }
</style>
