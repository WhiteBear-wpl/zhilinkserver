<template>
  <div class="max-w-2xl mx-auto">
    <div class="bg-white rounded-xl border border-slate-200 p-6">
      <h3 class="text-lg font-semibold text-slate-800 mb-6">创建工单</h3>
      <form @submit.prevent="handleCreate" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">标题 *</label>
          <input v-model="form.title" type="text" required class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">描述</label>
          <textarea v-model="form.description" rows="4" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"></textarea>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">优先级</label>
            <select v-model="form.priority" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="low">低</option>
              <option value="normal">普通</option>
              <option value="high">高</option>
              <option value="urgent">紧急</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">分类</label>
            <input v-model="form.category" placeholder="如: 硬件故障" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>
        <p v-if="error" class="text-red-500 text-sm">{{ error }}</p>
        <div class="flex gap-3 pt-2">
          <button type="submit" :disabled="loading" class="px-6 py-2.5 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50">
            {{ loading ? '创建中...' : '创建工单' }}
          </button>
          <router-link to="/workorders" class="px-6 py-2.5 border border-slate-300 text-slate-600 rounded-lg text-sm hover:bg-slate-50">取消</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { workorderApi } from '../api';

const router = useRouter();
const form = ref({ title: '', description: '', priority: 'normal', category: '' });
const loading = ref(false);
const error = ref('');

async function handleCreate() {
  error.value = '';
  loading.value = true;
  try {
    const res = await workorderApi.create(form.value);
    router.push(`/workorders/${res.data.id}`);
  } catch (e: any) {
    error.value = e.response?.data?.detail || '创建失败';
  } finally {
    loading.value = false;
  }
}
</script>