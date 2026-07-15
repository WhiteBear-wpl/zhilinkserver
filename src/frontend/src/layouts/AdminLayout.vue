<template>
  <div class="flex h-screen bg-slate-50">
    <!-- Sidebar -->
    <aside class="w-64 bg-white border-r border-slate-200 flex flex-col shrink-0">
      <div class="h-16 flex items-center px-6 border-b border-slate-200">
        <h1 class="text-lg font-bold text-slate-800">智联售后</h1>
      </div>
      <nav class="flex-1 overflow-y-auto p-4 space-y-1">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors"
          :class="isActive(item.path) ? 'bg-blue-50 text-blue-700' : 'text-slate-600 hover:bg-slate-100'"
        >
          <span class="text-lg">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
      <div class="p-4 border-t border-slate-200">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white text-sm font-medium">
            {{ user?.username?.[0]?.toUpperCase() }}
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-slate-700 truncate">{{ user?.username }}</p>
            <p class="text-xs text-slate-400">{{ roleLabel }}</p>
          </div>
          <button @click="logout" class="text-slate-400 hover:text-red-500 text-sm" title="退出登录">退出</button>
        </div>
      </div>
    </aside>

    <!-- Main -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <!-- Top bar -->
      <header class="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 shrink-0">
        <h2 class="text-base font-semibold text-slate-700">{{ pageTitle }}</h2>
        <div class="flex items-center gap-4">
          <router-link to="/notifications" class="relative text-slate-500 hover:text-slate-700">
            <span class="text-xl">🔔</span>
            <span v-if="unreadCount > 0" class="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">{{ unreadCount > 9 ? '9+' : unreadCount }}</span>
          </router-link>
        </div>
      </header>
      <!-- Content -->
      <main class="flex-1 overflow-y-auto p-6">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';
import { notifApi } from '../api';

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const user = computed(() => auth.user);
const unreadCount = ref(0);

const roleLabel = computed(() => {
  const map: Record<string, string> = { admin: '管理员', dispatcher: '调度员', engineer: '维修工', customer: '客户' };
  return map[user.value?.role || ''] || '';
});

const menuItems = computed(() => {
  const items: { path: string; label: string; icon: string }[] = [
    { path: '/', label: '首页', icon: '🏠' },
    { path: '/workorders', label: '工单管理', icon: '📋' },
  ];
  if (auth.isAdminOrDispatcher) {
    items.push(
      { path: '/workorders/create', label: '创建工单', icon: '➕' },
      { path: '/sla-dashboard', label: 'SLA监控', icon: '⏱' },
      { path: '/users', label: '用户管理', icon: '👥' },
      { path: '/providers', label: '服务商管理', icon: '🏢' },
      { path: '/sla-rules', label: 'SLA规则', icon: '⚙️' },
    );
  }
  return items;
});

const pageTitle = computed(() => {
  const map: Record<string, string> = {
    home: '首页',
    workorders: '工单管理',
    'workorder-create': '创建工单',
    'workorder-detail': '工单详情',
    'sla-dashboard': 'SLA监控看板',
    users: '用户管理',
    providers: '服务商管理',
    'sla-rules': 'SLA规则管理',
    notifications: '通知中心',
  };
  return map[route.name as string] || '智联售后';
});

function isActive(path: string) {
  return route.path === path || (path !== '/' && route.path.startsWith(path));
}

function logout() {
  auth.logout();
  router.push('/login');
}

async function fetchUnread() {
  try {
    const res = await notifApi.list({ unread_only: true, page_size: 1 });
    unreadCount.value = res.data.unread_count;
  } catch {}
}

onMounted(() => {
  fetchUnread();
  setInterval(fetchUnread, 30000);
});
</script>