<template>
  <div class="space-y-4">
    <div class="flex justify-between items-center">
      <h3 class="text-lg font-semibold text-slate-800">SLA规则管理</h3>
      <button @click="showForm = true; editing = null" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">+ 新增规则</button>
    </div>
    <div class="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-50 text-slate-600">
            <th class="text-left px-6 py-3 font-medium">分类</th>
            <th class="text-left px-6 py-3 font-medium">优先级</th>
            <th class="text-left px-6 py-3 font-medium">响应时效(分钟)</th>
            <th class="text-left px-6 py-3 font-medium">解决时效(分钟)</th>
            <th class="text-left px-6 py-3 font-medium">状态</th>
            <th class="text-left px-6 py-3 font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="r in rules" :key="r.id" class="hover:bg-slate-50">
            <td class="px-6 py-4 text-slate-600">{{ r.category || '默认' }}</td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="priorityClass(r.priority)">{{ priorityLabel(r.priority) }}</span></td>
            <td class="px-6 py-4 font-mono">{{ r.response_minutes }}</td>
            <td class="px-6 py-4 font-mono">{{ r.resolution_minutes }}</td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="r.is_active ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'">{{ r.is_active ? '启用' : '禁用' }}</span></td>
            <td class="px-6 py-4">
              <button @click="edit(r)" class="text-xs text-blue-600 hover:underline mr-3">编辑</button>
              <button @click="confirmDelete(r)" class="text-xs text-red-600 hover:underline">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Form modal -->
    <div v-if="showForm" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showForm = false">
      <div class="bg-white rounded-xl p-6 w-96 shadow-xl">
        <h3 class="text-lg font-semibold mb-4">{{ editing ? '编辑SLA规则' : '新增SLA规则' }}</h3>
        <form @submit.prevent="handleSubmit" class="space-y-3">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">分类</label>
            <input v-model="form.category" placeholder="留空为默认规则" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">优先级</label>
            <select v-model="form.priority" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
              <option value="low">低</option>
              <option value="normal">普通</option>
              <option value="high">高</option>
              <option value="urgent">紧急</option>
            </select>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">响应时效(分钟)</label>
              <input v-model.number="form.response_minutes" type="number" min="1" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">解决时效(分钟)</label>
              <input v-model.number="form.resolution_minutes" type="number" min="1" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
            </div>
          </div>
          <div class="flex gap-3 pt-2 justify-end">
            <button type="button" @click="showForm = false" class="px-4 py-2 border border-slate-300 rounded-lg text-sm">取消</button>
            <button type="submit" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">{{ editing ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { slaRuleApi } from '../api';

const rules = ref<any[]>([]);
const showForm = ref(false);
const editing = ref<any>(null);
const form = ref({ category: '', priority: 'normal', response_minutes: 30, resolution_minutes: 240 });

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

async function loadList() {
  try {
    const res = await slaRuleApi.list();
    rules.value = res.data;
  } catch {}
}

function edit(r: any) {
  editing.value = r;
  form.value = {
    category: r.category || '',
    priority: r.priority,
    response_minutes: r.response_minutes,
    resolution_minutes: r.resolution_minutes,
  };
  showForm.value = true;
}

async function handleSubmit() {
  try {
    const data = { ...form.value };
    if (!data.category) data.category = null;
    if (editing.value) {
      await slaRuleApi.update(editing.value.id, data);
    } else {
      await slaRuleApi.create(data);
    }
    showForm.value = false;
    await loadList();
  } catch {}
}

async function confirmDelete(r: any) {
  if (!confirm(`确定删除此SLA规则吗？`)) return;
  try {
    await slaRuleApi.delete(r.id);
    await loadList();
  } catch {}
}

onMounted(loadList);
</script>