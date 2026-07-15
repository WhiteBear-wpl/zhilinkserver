<template>
  <div class="min-h-screen flex items-center justify-center bg-slate-100 px-4">
    <div class="w-full max-w-sm bg-white rounded-xl shadow-sm border border-slate-200 p-8">
      <h1 class="text-2xl font-bold text-center text-slate-800 mb-2">智联售后工单管理系统</h1>
      <p class="text-sm text-slate-500 text-center mb-6">请登录您的账户</p>
      <form @submit.prevent="handleLogin" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">用户名</label>
          <input v-model="username" type="text" required class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent" placeholder="请输入用户名" />
        </div>
        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">密码</label>
          <input v-model="password" type="password" required class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent" placeholder="请输入密码" />
        </div>
        <p v-if="error" class="text-red-500 text-sm">{{ error }}</p>
        <button type="submit" :disabled="loading" class="w-full py-2.5 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors">
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      <p class="text-sm text-slate-500 text-center mt-4">
        还没有账户？<router-link to="/register" class="text-blue-600 hover:underline">注册</router-link>
      </p>
      <div class="mt-4 p-3 bg-slate-50 rounded-lg text-xs text-slate-500">
        <p class="font-medium mb-1">演示账号：</p>
        <p>管理员: admin / admin123</p>
        <p>维修工: engineer1 / pass123</p>
        <p>客户: customer1 / pass123</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';

const router = useRouter();
const auth = useAuthStore();

const username = ref('');
const password = ref('');
const loading = ref(false);
const error = ref('');

async function handleLogin() {
  error.value = '';
  loading.value = true;
  try {
    await auth.login(username.value, password.value);
    if (auth.user?.role === 'engineer') {
      router.push('/mobile');
    } else {
      router.push('/');
    }
  } catch (e: any) {
    error.value = e.response?.data?.detail || '登录失败';
  } finally {
    loading.value = false;
  }
}
</script>