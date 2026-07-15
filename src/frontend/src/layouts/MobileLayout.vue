<template>
  <div class="min-h-screen bg-slate-50 max-w-md mx-auto">
    <!-- Mobile header -->
    <header class="bg-white border-b border-slate-200 px-4 h-14 flex items-center justify-between sticky top-0 z-10">
      <button v-if="showBack" @click="goBack" class="text-slate-600 text-lg">←</button>
      <h1 class="text-base font-semibold text-slate-800">{{ pageTitle }}</h1>
      <div class="w-8"></div>
    </header>
    <!-- Content -->
    <main class="p-4 pb-20">
      <router-view />
    </main>
    <!-- Bottom nav -->
    <nav class="fixed bottom-0 left-1/2 -translate-x-1/2 max-w-md w-full bg-white border-t border-slate-200 flex justify-around py-2 z-10">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="flex flex-col items-center gap-0.5 text-xs"
        :class="isActive(item.path) ? 'text-blue-600' : 'text-slate-400'"
      >
        <span class="text-xl">{{ item.icon }}</span>
        <span>{{ item.label }}</span>
      </router-link>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const showBack = computed(() => route.name !== 'mobile-home');

const pageTitle = computed(() => {
  const map: Record<string, string> = {
    'mobile-home': '我的工作台',
    'mobile-workorders': '工单列表',
    'mobile-workorder-detail': '工单详情',
    'mobile-sign': '电子签名',
    'mobile-photo': '拍照上传',
  };
  return map[route.name as string] || '智联售后';
});

const navItems = [
  { path: '/mobile', label: '工作台', icon: '🏠' },
  { path: '/mobile/workorders', label: '工单', icon: '📋' },
  { path: '/mobile/sign', label: '签到', icon: '✍️' },
  { path: '/mobile/photo', label: '拍照', icon: '📷' },
];

function isActive(path: string) {
  return route.path === path;
}

function goBack() {
  router.back();
}
</script>