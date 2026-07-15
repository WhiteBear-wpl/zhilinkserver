<template>
  <div class="space-y-4">
    <!-- Filters -->
    <div class="bg-white rounded-xl border border-slate-200 p-4 flex flex-wrap gap-3 items-center">
      <input v-model="search" placeholder="搜索工单号/标题..." class="px-3 py-2 border border-slate-300 rounded-lg text-sm w-64 focus:outline-none focus:ring-2 focus:ring-blue-500" @keyup.enter="loadList" />
      <select v-model="statusFilter" class="px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" @change="loadList">
        <option value="">全部状态</option>
        <option v-for="(label, key) in statusMap" :key="key" :value="key">{{ label }}</option>
      </select>
      <select v-model="priorityFilter" class="px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" @change="loadList">
        <option value="">全部优先级</option>
        <option value="low">低</option>
        <option value="normal">普通</option>
        <option value="high">高</option>
        <option value="urgent">紧急</option>
      </select>
      <button @click="loadList" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">搜索</button>
      <router-link to="/workorders/create" class="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700 ml-auto">+ 新建工单</router-link>
    </div>

    <!-- Table -->
    <div class="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-50 text-slate-600">
            <th class="text-left px-6 py-3 font-medium">工单号</th>
            <th class="text-left px-6 py-3 font-medium">标题</th>
            <th class="text-left px-6 py-3 font-medium">优先级</th>
            <th class="text-left px-6 py-3 font-medium">状态</th>
            <th class="text-left px-6 py-3 font-medium">创建时间</th>
            <th class="text-left px-6 py-3 font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="wo in list" :key="wo.id" class="hover:bg-slate-50">
            <td class="px-6 py-4 text-slate-500 font-mono text-xs">{{ wo.order_no }}</td>
            <td class="px-6 py-4 font-medium text-slate-800">
              <router-link :to="`/workorders/${wo.id}`" class="hover:text-blue-600">{{ wo.title }}</router-link>
            </td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="priorityClass(wo.priority)">{{ priorityLabel(wo.priority) }}</span></td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="statusClass(wo.status)">{{ statusLabel(wo.status) }}</span></td>
            <td class="px-6 py-4 text-slate-500 text-xs">{{ formatDate(wo.created_at) }}</td>
            <td class="px-6 py-4">
              <router-link :to="`/workorders/${wo.id}`" class="text-blue-600 hover:underline text-xs">查看</router-link>
            </td>
          </tr>
          <tr v-if="list.length === 0">
            <td colspan="6" class="px-6 py-12 text-center text-slate-400">暂无工单数据</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Pagination -->
    <div class="flex items-center justify-between text-sm text-slate-500">
      <span>共 {{ total }} 条</span>
      <div class="flex gap-2">
        <button :disabled="page <= 1" @click="page--; loadList()" class="px-3 py-1.5 border border-slate-300 rounded-lg disabled:opacity-50 hover:bg-slate-50">上一页</button>
        <span class="px-3 py-1.5 text-slate-600">第 {{ page }} / {{ totalPages }} 页</span>
        <button :disabled="page >= totalPages" @click="page++; loadList()" class="px-3 py-1.5 border border-slate-300 rounded-lg disabled:opacity-50 hover:bg-slate-50">下一页</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { workorderApi } from '../api';

const list = ref<any[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = 15;
const search = ref('');
const statusFilter = ref('');
const priorityFilter = ref('');

const totalPages = computed(() => Math.ceil(total.value / pageSize));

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

function priorityClass(p: string) {
  const map: Record<string, string> = {
    low: 'bg-slate-100 text-slate-600', normal: 'bg-blue-50 text-blue-700',
    high: 'bg-orange-50 text-orange-700', urgent: 'bg-red-50 text-red-700',
  };
  return map[p] || 'bg-slate-100 text-slate-500';
}

function formatDate(d: string) {
  return d ? new Date(d).toLocaleString('zh-CN') : '';
}

async function loadList() {
  try {
    const res = await workorderApi.list({
      page: page.value,
      page_size: pageSize,
      search: search.value || undefined,
      status: statusFilter.value || undefined,
      priority: priorityFilter.value || undefined,
    });
    list.value = res.data.items;
    total.value = res.data.total;
  } catch {}
}

onMounted(loadList);
</script>