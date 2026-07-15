<template>
  <div class="space-y-4">
    <div class="bg-white rounded-xl border border-slate-200 p-4">
      <h3 class="text-sm font-semibold text-slate-700 mb-4">拍照上传</h3>
      <div class="space-y-3">
        <div class="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center" @click="triggerFileInput">
          <div v-if="!previewUrl">
            <span class="text-4xl block mb-2">📷</span>
            <p class="text-sm text-slate-400">点击拍照或选择照片</p>
          </div>
          <img v-else :src="previewUrl" class="max-w-full rounded-lg mx-auto" />
        </div>
        <input ref="fileInput" type="file" accept="image/*" capture="environment" class="hidden" @change="onFileSelect" />

        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">关联工单</label>
          <select v-model="selectedOrder" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="">请选择工单（可选）</option>
            <option v-for="wo in orders" :key="wo.id" :value="wo.id">{{ wo.order_no }} - {{ wo.title }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1">备注</label>
          <input v-model="remark" placeholder="如: 设备照片" class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm" />
        </div>

        <button @click="upload" :disabled="!previewUrl || uploading" class="w-full py-2.5 bg-blue-600 text-white rounded-xl text-sm font-medium disabled:opacity-50">
          {{ uploading ? '上传中...' : '上传照片' }}
        </button>
        <p v-if="uploaded" class="text-sm text-green-600 text-center">✅ 上传成功！</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { workorderApi } from '../../api';

const fileInput = ref<HTMLInputElement | null>(null);
const previewUrl = ref('');
const selectedOrder = ref('');
const remark = ref('');
const uploading = ref(false);
const uploaded = ref(false);
const orders = ref<any[]>([]);

function triggerFileInput() {
  fileInput.value?.click();
}

function onFileSelect(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  previewUrl.value = URL.createObjectURL(file);
  uploaded.value = false;
}

async function upload() {
  if (!previewUrl.value) return;
  uploading.value = true;
  // Simulate upload - in production, use FormData to send to backend
  await new Promise((r) => setTimeout(r, 1000));
  uploaded.value = true;
  uploading.value = false;
}

onMounted(async () => {
  try {
    const res = await workorderApi.list({ page_size: 50 });
    orders.value = res.data.items;
  } catch {}
});
</script>