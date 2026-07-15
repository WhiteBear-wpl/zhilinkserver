<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h3 class="text-lg font-semibold text-slate-800">通知中心</h3>
      <button v-if="unreadCount > 0" @click="markAllRead" class="text-sm text-blue-600 hover:underline">全部已读</button>
    </div>
    <div class="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
      <div v-for="n in notifications" :key="n.id" class="px-6 py-4 flex items-start gap-4 hover:bg-slate-50 cursor-pointer" @click="markRead(n)">
        <div class="mt-1">
          <div class="w-2 h-2 rounded-full" :class="n.is_read ? 'bg-transparent' : 'bg-blue-500'"></div>
        </div>
        <div class="flex-1 min-w-0">
          <p class="text-sm font-medium" :class="n.is_read ? 'text-slate-600' : 'text-slate-800'">{{ n.title }}</p>
          <p class="text-xs text-slate-400 mt-1">{{ n.message }}</p>
          <p class="text-xs text-slate-400 mt-1">{{ formatDate(n.created_at) }}</p>
        </div>
        <span class="text-xs text-slate-400 px-2 py-1 rounded bg-slate-100">{{ typeLabel(n.notification_type) }}</span>
      </div>
      <div v-if="notifications.length === 0" class="px-6 py-8 text-center text-sm text-slate-400">暂无通知</div>
    </div>
    <div class="flex items-center justify-between text-sm text-slate-500">
      <span>共 {{ total }} 条，未读 {{ unreadCount }} 条</span>
      <div class="flex gap-2">
        <button :disabled="page <= 1" @click="page--; loadList()" class="px-3 py-1.5 border border-slate-300 rounded-lg disabled:opacity-50">上一页</button>
        <span class="px-3 py-1.5">{{ page }} / {{ totalPages }}</span>
        <button :disabled="page >= totalPages" @click="page++; loadList()" class="px-3 py-1.5 border border-slate-300 rounded-lg disabled:opacity-50">下一页</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { notifApi } from '../api';

const notifications = ref<any[]>([]);
const total = ref(0);
const unreadCount = ref(0);
const page = ref(1);
const pageSize = 15;

const totalPages = computed(() => Math.ceil(total.value / pageSize));

function typeLabel(t: string) {
  const map: Record<string, string> = { system: '系统', sla_warning: 'SLA预警', dispatch: '派单' };
  return map[t] || t;
}

function formatDate(d: string) { return d ? new Date(d).toLocaleString('zh-CN') : ''; }

async function loadList() {
  try {
    const res = await notifApi.list({ page: page.value, page_size: pageSize });
    notifications.value = res.data.items;
    total.value = res.data.total;
    unreadCount.value = res.data.unread_count;
  } catch {}
}

async function markRead(n: any) {
  if (n.is_read) return;
  try {
    await notifApi.markRead(n.id);
    n.is_read = true;
    unreadCount.value = Math.max(0, unreadCount.value - 1);
  } catch {}
}

async function markAllRead() {
  try {
    await notifApi.markAllRead();
    notifications.value.forEach((n: any) => n.is_read = true);
    unreadCount.value = 0;
  } catch {}
}

onMounted(loadList);
</script>