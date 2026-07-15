<template>
  <div class="max-w-3xl mx-auto" v-if="wo">
    <div class="bg-white rounded-xl border border-slate-200 p-6">
      <!-- Header -->
      <div class="flex items-start justify-between mb-6">
        <div>
          <h3 class="text-xl font-bold text-slate-800">{{ wo.title }}</h3>
          <p class="text-sm text-slate-400 mt-1 font-mono">{{ wo.order_no }}</p>
        </div>
        <span class="text-sm px-3 py-1 rounded-full" :class="statusClass(wo.status)">{{ statusLabel(wo.status) }}</span>
      </div>

      <!-- Info grid -->
      <div class="grid grid-cols-2 gap-4 mb-6 p-4 bg-slate-50 rounded-lg">
        <div>
          <p class="text-xs text-slate-400">优先级</p>
          <p class="text-sm font-medium">{{ priorityLabel(wo.priority) }}</p>
        </div>
        <div>
          <p class="text-xs text-slate-400">分类</p>
          <p class="text-sm font-medium">{{ wo.category || '-' }}</p>
        </div>
        <div>
          <p class="text-xs text-slate-400">响应截止</p>
          <p class="text-sm font-medium">{{ formatDate(wo.response_deadline) || '-' }}</p>
        </div>
        <div>
          <p class="text-xs text-slate-400">解决截止</p>
          <p class="text-sm font-medium" :class="isOverdue ? 'text-red-600 font-bold' : ''">{{ formatDate(wo.sla_deadline) || '-' }}</p>
        </div>
        <div>
          <p class="text-xs text-slate-400">创建时间</p>
          <p class="text-sm font-medium">{{ formatDate(wo.created_at) }}</p>
        </div>
        <div>
          <p class="text-xs text-slate-400">完成时间</p>
          <p class="text-sm font-medium">{{ formatDate(wo.completed_at) || '-' }}</p>
        </div>
      </div>

      <!-- Description -->
      <div class="mb-6">
        <h4 class="text-sm font-semibold text-slate-700 mb-2">描述</h4>
        <p class="text-sm text-slate-600 whitespace-pre-wrap">{{ wo.description || '暂无描述' }}</p>
      </div>

      <!-- Rating -->
      <div v-if="wo.rating" class="mb-6 p-4 bg-yellow-50 rounded-lg">
        <h4 class="text-sm font-semibold text-slate-700 mb-1">评价</h4>
        <p class="text-sm">评分: {{ wo.rating }}/5</p>
        <p v-if="wo.rating_comment" class="text-sm text-slate-600 mt-1">{{ wo.rating_comment }}</p>
      </div>

      <!-- Actions -->
      <div class="flex flex-wrap gap-3 pt-4 border-t border-slate-200">
        <!-- Dispatch (admin/dispatcher) -->
        <button v-if="canDispatch" @click="showDispatch = true" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">派单</button>
        <!-- Accept (engineer) -->
        <button v-if="canAccept" @click="transition('accepted')" class="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700">接单</button>
        <!-- Start service (engineer) -->
        <button v-if="canStart" @click="transition('in_progress')" class="px-4 py-2 bg-cyan-600 text-white rounded-lg text-sm hover:bg-cyan-700">开始服务</button>
        <!-- Complete (engineer) -->
        <button v-if="canComplete" @click="transition('completed')" class="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700">标记完工</button>
        <!-- Rate (reporter) -->
        <button v-if="canRate" @click="showRating = true" class="px-4 py-2 bg-purple-600 text-white rounded-lg text-sm hover:bg-purple-700">评价</button>
        <!-- Cancel (reporter) -->
        <button v-if="canCancel" @click="transition('cancelled')" class="px-4 py-2 border border-red-300 text-red-600 rounded-lg text-sm hover:bg-red-50">取消工单</button>
        <router-link to="/workorders" class="px-4 py-2 border border-slate-300 text-slate-600 rounded-lg text-sm hover:bg-slate-50">返回列表</router-link>
      </div>
    </div>

    <!-- Dispatch modal -->
    <div v-if="showDispatch" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showDispatch = false">
      <div class="bg-white rounded-xl p-6 w-96 shadow-xl">
        <h3 class="text-lg font-semibold mb-4">派单</h3>
        <div class="space-y-3">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">指派维修工</label>
            <select v-model="dispatch.assignee_id" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
              <option value="">请选择</option>
              <option v-for="e in engineers" :key="e.id" :value="e.id">{{ e.username }}</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">服务商</label>
            <select v-model="dispatch.provider_id" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
              <option value="">请选择</option>
              <option v-for="p in providers" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
          </div>
        </div>
        <div class="flex gap-3 mt-6 justify-end">
          <button @click="showDispatch = false" class="px-4 py-2 border border-slate-300 rounded-lg text-sm">取消</button>
          <button @click="doDispatch" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">确认派单</button>
        </div>
      </div>
    </div>

    <!-- Rating modal -->
    <div v-if="showRating" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showRating = false">
      <div class="bg-white rounded-xl p-6 w-96 shadow-xl">
        <h3 class="text-lg font-semibold mb-4">评价工单</h3>
        <div class="space-y-3">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">评分</label>
            <div class="flex gap-2">
              <button v-for="s in 5" :key="s" @click="rating.score = s" class="w-10 h-10 rounded-lg text-lg" :class="s <= rating.score ? 'bg-yellow-400 text-white' : 'bg-slate-100'">{{ s }}</button>
            </div>
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">评价内容</label>
            <textarea v-model="rating.comment" rows="3" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"></textarea>
          </div>
        </div>
        <div class="flex gap-3 mt-6 justify-end">
          <button @click="showRating = false" class="px-4 py-2 border border-slate-300 rounded-lg text-sm">取消</button>
          <button @click="doRating" class="px-4 py-2 bg-purple-600 text-white rounded-lg text-sm hover:bg-purple-700">提交评价</button>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="text-center py-12 text-slate-400">加载中...</div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { workorderApi, adminApi, providerApi } from '../api';
import { useAuthStore } from '../stores/auth';

const route = useRoute();
const auth = useAuthStore();
const wo = ref<any>(null);
const showDispatch = ref(false);
const showRating = ref(false);
const engineers = ref<any[]>([]);
const providers = ref<any[]>([]);
const dispatch = ref({ assignee_id: '', provider_id: '' });
const rating = ref({ score: 0, comment: '' });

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

const canDispatch = computed(() => wo.value?.status === 'pending' && (auth.isAdmin || auth.isDispatcher));
const canAccept = computed(() => wo.value?.status === 'assigned' && auth.isEngineer);
const canStart = computed(() => wo.value?.status === 'accepted' && auth.isEngineer);
const canComplete = computed(() => wo.value?.status === 'in_progress' && auth.isEngineer);
const canRate = computed(() => wo.value?.status === 'completed' && auth.user?.id === wo.value?.reporter_id);
const canCancel = computed(() => ['pending', 'assigned'].includes(wo.value?.status) && auth.user?.id === wo.value?.reporter_id);

async function transition(target: string) {
  try {
    const res = await workorderApi.updateStatus(wo.value.id, { target_status: target });
    wo.value = res.data;
  } catch (e: any) {
    alert(e.response?.data?.detail || '操作失败');
  }
}

async function doDispatch() {
  if (!dispatch.value.assignee_id) { alert('请选择维修工'); return; }
  try {
    const res = await workorderApi.updateStatus(wo.value.id, {
      target_status: 'assigned',
      assignee_id: dispatch.value.assignee_id,
      provider_id: dispatch.value.provider_id || undefined,
    });
    wo.value = res.data;
    showDispatch.value = false;
  } catch (e: any) {
    alert(e.response?.data?.detail || '派单失败');
  }
}

async function doRating() {
  if (!rating.value.score) { alert('请选择评分'); return; }
  try {
    const res = await workorderApi.updateStatus(wo.value.id, {
      target_status: 'rated',
      rating: rating.value.score,
      rating_comment: rating.value.comment || undefined,
    });
    wo.value = res.data;
    showRating.value = false;
  } catch (e: any) {
    alert(e.response?.data?.detail || '评价失败');
  }
}

onMounted(async () => {
  const id = route.params.id as string;
  try {
    const res = await workorderApi.get(id);
    wo.value = res.data;
  } catch {}
  try {
    const engRes = await adminApi.listUsers('engineer');
    engineers.value = engRes.data;
  } catch {}
  try {
    const provRes = await providerApi.list();
    providers.value = provRes.data;
  } catch {}
});
</script>