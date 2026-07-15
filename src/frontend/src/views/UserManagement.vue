<template>
  <div class="space-y-4">
    <div class="flex justify-between items-center">
      <h3 class="text-lg font-semibold text-slate-800">用户管理</h3>
    </div>
    <div class="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="bg-slate-50 text-slate-600">
            <th class="text-left px-6 py-3 font-medium">用户名</th>
            <th class="text-left px-6 py-3 font-medium">角色</th>
            <th class="text-left px-6 py-3 font-medium">电话</th>
            <th class="text-left px-6 py-3 font-medium">邮箱</th>
            <th class="text-left px-6 py-3 font-medium">状态</th>
            <th class="text-left px-6 py-3 font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="u in users" :key="u.id" class="hover:bg-slate-50">
            <td class="px-6 py-4 font-medium text-slate-800">{{ u.username }}</td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="roleClass(u.role)">{{ roleLabel(u.role) }}</span></td>
            <td class="px-6 py-4 text-slate-500">{{ u.phone || '-' }}</td>
            <td class="px-6 py-4 text-slate-500">{{ u.email || '-' }}</td>
            <td class="px-6 py-4"><span class="text-xs px-2 py-1 rounded-full" :class="u.is_active ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'">{{ u.is_active ? '启用' : '禁用' }}</span></td>
            <td class="px-6 py-4">
              <button @click="toggleActive(u)" class="text-xs text-blue-600 hover:underline mr-3">{{ u.is_active ? '禁用' : '启用' }}</button>
              <button @click="confirmDelete(u)" class="text-xs text-red-600 hover:underline">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { adminApi } from '../api';

const users = ref<any[]>([]);

const roleMap: Record<string, string> = { admin: '管理员', dispatcher: '调度员', engineer: '维修工', customer: '客户' };
function roleLabel(r: string) { return roleMap[r] || r; }
function roleClass(r: string) {
  const map: Record<string, string> = {
    admin: 'bg-red-50 text-red-700', dispatcher: 'bg-orange-50 text-orange-700',
    engineer: 'bg-blue-50 text-blue-700', customer: 'bg-green-50 text-green-700',
  };
  return map[r] || 'bg-slate-100 text-slate-500';
}

async function toggleActive(u: any) {
  try {
    await adminApi.updateUser(u.id, { is_active: !u.is_active });
    u.is_active = !u.is_active;
  } catch {}
}

async function confirmDelete(u: any) {
  if (!confirm(`确定删除用户 ${u.username} 吗？`)) return;
  try {
    await adminApi.deleteUser(u.id);
    users.value = users.value.filter((x: any) => x.id !== u.id);
  } catch {}
}

onMounted(async () => {
  try {
    const res = await adminApi.listUsers();
    users.value = res.data;
  } catch {}
});
</script>