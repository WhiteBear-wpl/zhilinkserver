<template>
  <div class="space-y-6">
    <!-- Stats cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">正常</p>
        <p class="text-2xl font-bold text-green-600 mt-1">{{ stats.normal }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">即将超时</p>
        <p class="text-2xl font-bold text-orange-600 mt-1">{{ stats.warning }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">已超时</p>
        <p class="text-2xl font-bold text-red-600 mt-1">{{ stats.overdue }}</p>
      </div>
      <div class="bg-white rounded-xl border border-slate-200 p-5">
        <p class="text-sm text-slate-500">活跃工单总数</p>
        <p class="text-2xl font-bold text-slate-800 mt-1">{{ stats.total }}</p>
      </div>
    </div>

    <!-- Overdue list -->
    <div class="bg-white rounded-xl border border-slate-200">
      <div class="px-6 py-4 border-b border-slate-200">
        <h3 class="font-semibold text-slate-800">超时工单列表</h3>
      </div>
      <div class="divide-y divide-slate-100">
        <div v-for="wo in overdueList" :key="wo.id" class="px-6 py-4 flex items-center justify-between hover:bg-slate-50">
          <div class="flex-1 min-w-0">
            <router-link :to="`/workorders/${wo.id}`" class="text-sm font-medium text-slate-800 hover:text-blue-600">{{ wo.title }}</router-link>
            <p class="text-xs text-slate-400 mt-0.5">{{ wo.order_no }} · 截止: {{ formatDate(wo.sla_deadline) }}</p>
          </div>
          <span class="text-xs px-2 py-1 rounded-full bg-red-50 text-red-700">{{ statusLabel(wo.status) }}</span>
        </div>
        <div v-if="overdueList.length === 0" class="px-6 py-8 text-center text-sm text-slate-400">暂无超时工单</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { workorderApi } from '../api';

const stats = ref({ normal: 0, warning: 0, overdue: 0, total: 0 });
const overdueList = ref<any[]>([]);

const statusMap: Record<string, string> = {
  pending: '待派单', assigned: '已派单', accepted: '已接单',
  in_progress: '服务中', completed: '已完工', rated: '已评价',
  cancelled: '已取消', rejected: '已驳回',
};

function statusLabel(s: string) { return statusMap[s] || s; }
function formatDate(d: string) { return d ? new Date(d).toLocaleString('zh-CN') : ''; }

onMounted(async () => {
  try {
    const statsRes = await workorderApi.slaStats();
    stats.value = statsRes.data;
  } catch {}
  try {
    const overdueRes = await workorderApi.slaOverdue();
    overdueList.value = overdueRes.data;
  } catch {}
});
</script>