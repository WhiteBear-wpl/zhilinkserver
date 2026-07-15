<template>
  <div class="space-y-4">
    <div class="flex justify-between items-center">
      <h3 class="text-lg font-semibold text-slate-800">服务商管理</h3>
      <button @click="showForm = true; editing = null" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">+ 新增服务商</button>
    </div>
    <div class="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-50 text-slate-600">
            <th class="text-left px-6 py-3 font-medium">名称</th>
            <th class="text-left px-6 py-3 font-medium">联系人</th>
            <th class="text-left px-6 py-3 font-medium">电话</th>
            <th class="text-left px-6 py-3 font-medium">地址</th>
            <th class="text-left px-6 py-3 font-medium">状态</th>
            <th class="text-left px-6 py-3 font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="p in providers" :key="p.id" class="hover:bg-slate-50">
            <td class="px-6 py-4 font-medium text-slate-800">{{ p.name }}</td>
            <td class="px-6 py-4 text-slate-500">{{ p.contact_person || '-' }}</td>
            <td class="px-6 py-4 text-slate-500">{{ p.contact_phone || '-' }}</td>
            <td class="px-6 py-4 text-slate-500 text-xs">{{ p.address || '-' }}</td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="p.is_active ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'">{{ p.is_active ? '启用' : '禁用' }}</span></td>
            <td class="px-6 py-4">
              <button @click="edit(p)" class="text-xs text-blue-600 hover:underline mr-3">编辑</button>
              <button @click="confirmDelete(p)" class="text-xs text-red-600 hover:underline">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Form modal -->
    <div v-if="showForm" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showForm = false">
      <div class="bg-white rounded-xl p-6 w-96 shadow-xl">
        <h3 class="text-lg font-semibold mb-4">{{ editing ? '编辑服务商' : '新增服务商' }}</h3>
        <form @submit.prevent="handleSubmit" class="space-y-3">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">名称 *</label>
            <input v-model="form.name" required class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">联系人</label>
            <input v-model="form.contact_person" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">电话</label>
            <input v-model="form.contact_phone" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">地址</label>
            <input v-model="form.address" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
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
import { providerApi } from '../api';

const providers = ref<any[]>([]);
const showForm = ref(false);
const editing = ref<any>(null);
const form = ref({ name: '', contact_person: '', contact_phone: '', address: '' });

async function loadList() {
  try {
    const res = await providerApi.list();
    providers.value = res.data;
  } catch {}
}

function edit(p: any) {
  editing.value = p;
  form.value = { name: p.name, contact_person: p.contact_person || '', contact_phone: p.contact_phone || '', address: p.address || '' };
  showForm.value = true;
}

async function handleSubmit() {
  try {
    if (editing.value) {
      await providerApi.update(editing.value.id, form.value);
    } else {
      await providerApi.create(form.value);
    }
    showForm.value = false;
    await loadList();
  } catch {}
}

async function confirmDelete(p: any) {
  if (!confirm(`确定删除服务商 ${p.name} 吗？`)) return;
  try {
    await providerApi.delete(p.id);
    await loadList();
  } catch {}
}

onMounted(loadList);
</script>