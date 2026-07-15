<template>
  <div class="space-y-6">
    <!-- Stats cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">工单总数</p>
        <p class="text-2xl font-bold text-slate-800 mt-1">{{ stats.total }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">待处理</p>
        <p class="text-2xl font-bold text-amber-600 mt-1">{{ stats.pending }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">进行中</p>
        <p class="text-2xl font-bold text-blue-600 mt-1">{{ stats.in_progress }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">已完成</p>
        <p class="text-2xl font-bold text-green-600 mt-1">{{ stats.completed }}</p>
      </div>
    </div>

    <!-- Recent workorders -->
    <div class="bg-white rounded-xl border border-slate-200">
      <div class="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
        <h3 class="font-semibold text-slate-800">最近工单</h3>
        <router-link to="/workorders" class="text-sm text-blue-600 hover:underline">查看全部</router-link>
      </div>
      <div class="divide-y divide-slate-100">
        <div v-for="wo in recentOrders" :key="wo.id" class="px-6 py-4 flex items-center justify-between hover:bg-slate-50">
          <div class="flex-1 min-w-0">
            <router-link :to="`/workorders/${wo.id}`" class="text-sm font-medium text-slate-800 hover:text-blue-600 truncate block">{{ wo.title }}</router-link>
            <p class="text-xs text-slate-400 mt-0.5">{{ wo.order_no }} · {{ statusLabel(wo.status) }}</p>
          </div>
          <span class="text-xs px-2 py-1 rounded-full" :class="statusClass(wo.status)">{{ statusLabel(wo.status) }}</span>
        </div>
        <div v-if="recentOrders.length === 0" class="px-6 py-8 text-center text-sm text-slate-400">暂无工单数据</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { workorderApi } from '../api';

const stats = ref({ total: 0, pending: 0, in_progress: 0, completed: 0 });
const recentOrders = ref<any[]>([]);

const statusMap: Record<string, string> = {
  pending: '待派单', assigned: '已派单', accepted: '已接单',
  in_progress: '服务中', completed: '已完工', rated: '已评价',
  cancelled: '已取消', rejected: '已驳回',
};

function statusLabel(s: string) { return statusMap[s] || s; }

function statusClass(s: string) {
  const map: Record<string, string> = {
    pending: 'bg-yellow-50 text-yellow-700',
    assigned: 'bg-blue-50 text-blue-700',
    accepted: 'bg-indigo-50 text-indigo-700',
    in_progress: 'bg-cyan-50 text-cyan-700',
    completed: 'bg-green-50 text-green-700',
    rated: 'bg-purple-50 text-purple-700',
    cancelled: 'bg-slate-100 text-slate-500',
    rejected: 'bg-red-50 text-red-700',
  };
  return map[s] || 'bg-slate-100 text-slate-500';
}

onMounted(async () => {
  try {
    const res = await workorderApi.list({ page_size: 5 });
    recentOrders.value = res.data.items;

    // Count stats
    const all = await workorderApi.list({ page_size: 1000 });
    const items = all.data.items;
    stats.value = {
      total: all.data.total,
      pending: items.filter((i: any) => i.status === 'pending').length,
      in_progress: items.filter((i: any) => ['assigned', 'accepted', 'in_progress'].includes(i.status)).length,
      completed: items.filter((i: any) => ['completed', 'rated'].includes(i.status)).length,
    };
  } catch {}
});
</script>