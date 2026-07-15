<template>
  <div class="space-y-4" v-if="wo">
    <div class="bg-white rounded-xl border border-slate-200 p-4">
      <div class="flex items-start justify-between mb-3">
        <h3 class="text-base font-bold text-slate-800">{{ wo.title }}</h3>
        <span class="text-xs px-2 py-1 rounded-full" :class="statusClass(wo.status)">{{ statusLabel(wo.status) }}</span>
      </div>
      <p class="text-xs text-slate-400 font-mono mb-3">{{ wo.order_no }}</p>
      <div class="space-y-2 text-sm">
        <div class="flex justify-between">
          <span class="text-slate-400">优先级</span>
          <span class="font-medium">{{ priorityLabel(wo.priority) }}</span>
        </div>
        <div class="flex justify-between">
          <span class="text-slate-400">分类</span>
          <span class="font-medium">{{ wo.category || '-' }}</span>
        </div>
        <div class="flex justify-between">
          <span class="text-slate-400">状态</span>
          <span class="font-medium">{{ statusLabel(wo.status) }}</span>
        </div>
        <div class="flex justify-between">
          <span class="text-slate-400">截止时间</span>
          <span class="font-medium" :class="isOverdue ? 'text-red-600' : ''">{{ formatDate(wo.sla_deadline) || '-' }}</span>
        </div>
      </div>
    </div>

    <div class="bg-white rounded-xl border border-slate-200 p-4">
      <h4 class="text-sm font-semibold text-slate-700 mb-2">描述</h4>
      <p class="text-sm text-slate-600">{{ wo.description || '暂无描述' }}</p>
    </div>

    <!-- Actions -->
    <div class="flex gap-3">
      <button v-if="wo.status === 'assigned'" @click="transition('accepted')" class="flex-1 py-3 bg-indigo-600 text-white rounded-xl text-sm font-medium">接单</button>
      <button v-if="wo.status === 'accepted'" @click="transition('in_progress')" class="flex-1 py-3 bg-cyan-600 text-white rounded-xl text-sm font-medium">开始服务</button>
      <button v-if="wo.status === 'in_progress'" @click="transition('completed')" class="flex-1 py-3 bg-green-600 text-white rounded-xl text-sm font-medium">完工</button>
    </div>
  </div>
  <div v-else class="text-center py-12 text-slate-400 text-sm">加载中...</div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { workorderApi } from '../../api';

const route = useRoute();
const wo = ref<any>(null);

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

const isOverdue = computed(() => {
  if (!wo.value?.sla_deadline) return false;
  return new Date(wo.value.sla_deadline) < new Date();
});

async function transition(target: string) {
  try {
    const res = await workorderApi.updateStatus(wo.value.id, { target_status: target });
    wo.value = res.data;
  } catch (e: any) {
    alert(e.response?.data?.detail || '操作失败');
  }
}

onMounted(async () => {
  try {
    const res = await workorderApi.get(route.params.id as string);
    wo.value = res.data;
  } catch {}
});
</script>