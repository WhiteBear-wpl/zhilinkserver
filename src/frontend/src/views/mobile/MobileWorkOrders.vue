<template>
  <div class="space-y-3">
    <div class="flex gap-2 overflow-x-auto pb-2">
      <button
        v-for="tab in tabs"
        :key="tab.value"
        @click="activeTab = tab.value; loadList()"
        class="px-3 py-1.5 rounded-full text-xs whitespace-nowrap"
        :class="activeTab === tab.value ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-600'"
      >
        {{ tab.label }}
      </button>
    </div>

    <div v-for="wo in list" :key="wo.id" class="bg-white rounded-xl border border-slate-200 p-4">
      <div class="flex items-start justify-between mb-2">
        <router-link :to="`/mobile/workorders/${wo.id}`" class="text-sm font-medium text-slate-800 hover:text-blue-600">{{ wo.title }}</router-link>
        <span class="text-xs px-2 py-0.5 rounded-full" :class="statusClass(wo.status)">{{ statusLabel(wo.status) }}</span>
      </div>
      <p class="text-xs text-slate-400 font-mono mb-2">{{ wo.order_no }}</p>
      <div class="flex items-center justify-between text-xs text-slate-400">
        <span>{{ priorityLabel(wo.priority) }}</span>
        <span>{{ formatDate(wo.created_at) }}</span>
      </div>
    </div>
    <div v-if="list.length === 0" class="text-center py-8 text-xs text-slate-400">暂无工单</div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { workorderApi } from '../../api';

const tabs = [
  { label: '全部', value: '' },
  { label: '待派单', value: 'pending' },
  { label: '已派单', value: 'assigned' },
  { label: '服务中', value: 'in_progress' },
  { label: '已完成', value: 'completed' },
];
const activeTab = ref('');
const list = ref<any[]>([]);

const statusMap: Record<string, string> = {
  pending: '待派单', assigned: '已派单', accepted: '已接单',
  in_progress: '服务中', completed: '已完工', rated: '已评价',
  cancelled: '已取消', rejected: '已驳回',
};
function statusLabel(s: string) { return statusMap[s] || s; }
function statusClass(s: string) {
  const map: Record<string, string> = {
    pending: 'bg-yellow-50 text-yellow-700', assigned: 'bg-blue-50 text-blue-700',
    accepted: 'bg-indigo-50 text-indigo-700', in_progress: 'bg-cyan-50 text-cyan-700',
    completed: 'bg-green-50 text-green-700', rated: 'bg-purple-50 text-purple-700',
    cancelled: 'bg-slate-100 text-slate-500', rejected: 'bg-red-50 text-red-700',
  };
  return map[s] || 'bg-slate-100 text-slate-500';
}
function priorityLabel(p: string) {
  const map: Record<string, string> = { low: '低', normal: '普通', high: '高', urgent: '紧急' };
  return map[p] || p;
}
function formatDate(d: string) { return d ? new Date(d).toLocaleString('zh-CN') : ''; }

async function loadList() {
  try {
    const res = await workorderApi.list({
      status: activeTab.value || undefined,
      page_size: 50,
    });
    list.value = res.data.items;
  } catch {}
}

onMounted(loadList);
</script>