<template>
  <div class="space-y-4">
    <!-- User info -->
    <div class="bg-white rounded-xl border border-slate-200 p-4">
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-blue-500 flex items-center justify-center text-white text-lg font-bold">
          {{ user?.username?.[0]?.toUpperCase() }}
        </div>
        <div>
          <p class="font-semibold text-slate-800">{{ user?.username }}</p>
          <p class="text-xs text-slate-400">{{ roleLabel }}</p>
        </div>
      </div>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-3 gap-3">
      <div class="bg-white rounded-xl border border-slate-200 p-3 text-center">
        <p class="text-xs text-slate-400">待处理</p>
        <p class="text-xl font-bold text-amber-600">{{ stats.pending }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-3 text-center">
        <p class="text-xs text-slate-400">进行中</p>
        <p class="text-xl font-bold text-blue-600">{{ stats.in_progress }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-3 text-center">
        <p class="text-xs text-slate-400">已完成</p>
        <p class="text-xl font-bold text-green-600">{{ stats.completed }}</p>
      </div>
    </div>

    <!-- Quick actions -->
    <div class="grid grid-cols-2 gap-3">
      <router-link to="/mobile/workorders" class="bg-white rounded-xl border border-slate-200 p-4 flex flex-col items-center gap-2 hover:bg-slate-50">
        <span class="text-3xl">📋</span>
        <span class="text-sm font-medium text-slate-700">我的工单</span>
      </router-link>
      <router-link to="/mobile/sign" class="bg-white rounded-xl border border-slate-200 p-4 flex flex-col items-center gap-2 hover:bg-slate-50">
        <span class="text-3xl">✍️</span>
        <span class="text-sm font-medium text-slate-700">签到</span>
      </router-link>
      <router-link to="/mobile/photo" class="bg-white rounded-xl border border-slate-200 p-4 flex flex-col items-center gap-2 hover:bg-slate-50">
        <span class="text-3xl">📷</span>
        <span class="text-sm font-medium text-slate-700">拍照上传</span>
      </router-link>
    </div>

    <!-- Recent notifications -->
    <div class="bg-white rounded-xl border border-slate-200">
      <div class="px-4 py-3 border-b border-slate-100 flex items-center justify-between">
        <span class="text-sm font-semibold text-slate-700">最近通知</span>
        <span v-if="unreadCount > 0" class="text-xs bg-red-500 text-white px-2 py-0.5 rounded-full">{{ unreadCount }}</span>
      </div>
      <div class="divide-y divide-slate-100">
        <div v-for="n in recentNotifs" :key="n.id" class="px-4 py-3">
          <p class="text-sm text-slate-700">{{ n.title }}</p>
          <p class="text-xs text-slate-400 mt-0.5">{{ formatDate(n.created_at) }}</p>
        </div>
        <div v-if="recentNotifs.length === 0" class="px-4 py-6 text-center text-xs text-slate-400">暂无通知</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useAuthStore } from '../../stores/auth';
import { workorderApi, notifApi } from '../../api';

const auth = useAuthStore();
const user = computed(() => auth.user);

const roleLabel = computed(() => {
  const map: Record<string, string> = { admin: '管理员', dispatcher: '调度员', engineer: '维修工', customer: '客户' };
  return map[user.value?.role || ''] || '';
});

const stats = ref({ pending: 0, in_progress: 0, completed: 0 });
const unreadCount = ref(0);
const recentNotifs = ref<any[]>([]);

function formatDate(d: string) { return d ? new Date(d).toLocaleString('zh-CN') : ''; }

onMounted(async () => {
  try {
    const all = await workorderApi.list({ page_size: 1000 });
    const items = all.data.items;
    stats.value = {
      pending: items.filter((i: any) => i.status === 'pending' || i.status === 'assigned').length,
      in_progress: items.filter((i: any) => ['accepted', 'in_progress'].includes(i.status)).length,
      completed: items.filter((i: any) => ['completed', 'rated'].includes(i.status)).length,
    };
  } catch {}
  try {
    const n = await notifApi.list({ page_size: 5 });
    recentNotifs.value = n.data.items;
    unreadCount.value = n.data.unread_count;
  } catch {}
});
</script>