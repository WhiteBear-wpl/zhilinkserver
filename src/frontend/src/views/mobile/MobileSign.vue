<template>
  <div class="space-y-4">
    <div class="bg-white rounded-xl border border-slate-200 p-4">
      <h3 class="text-sm font-semibold text-slate-700 mb-4">签到</h3>
      <div class="flex items-center gap-3 mb-4">
        <div class="flex-1">
          <p class="text-sm text-slate-500">当前位置</p>
          <p class="text-sm font-medium text-slate-800">{{ locationText }}</p>
        </div>
        <button v-if="!located" @click="getLocation" class="px-3 py-1.5 bg-blue-600 text-white rounded-lg text-xs">定位</button>
      </div>
      <div v-if="located" class="text-center">
        <p class="text-sm text-slate-500 mb-3">请在下方签名</p>
        <div class="border-2 border-dashed border-slate-300 rounded-xl mb-3">
          <canvas ref="canvasRef" @mousedown="startDraw" @mousemove="draw" @mouseup="stopDraw" @touchstart.prevent="touchStart" @touchmove.prevent="touchMove" @touchend="stopDraw" class="w-full h-40 rounded-xl cursor-crosshair"></canvas>
        </div>
        <div class="flex gap-3">
          <button @click="clearCanvas" class="flex-1 py-2.5 border border-slate-300 rounded-lg text-sm">清除</button>
          <button @click="submitSign" class="flex-1 py-2.5 bg-blue-600 text-white rounded-lg text-sm">提交签到</button>
        </div>
        <p v-if="submitted" class="text-sm text-green-600 mt-3">✅ 签到成功！</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';

const canvasRef = ref<HTMLCanvasElement | null>(null);
const locationText = ref('点击定位获取当前位置');
const located = ref(false);
const submitted = ref(false);
const isDrawing = ref(false);
let ctx: CanvasRenderingContext2D | null = null;

function getLocation() {
  if (!navigator.geolocation) {
    locationText.value = '浏览器不支持定位';
    return;
  }
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      locationText.value = `经度: ${pos.coords.longitude.toFixed(4)}, 纬度: ${pos.coords.latitude.toFixed(4)}`;
      located.value = true;
    },
    () => {
      locationText.value = '定位失败，请手动输入位置';
      located.value = true;
    }
  );
}

function setupCanvas() {
  const canvas = canvasRef.value;
  if (!canvas) return;
  canvas.width = canvas.offsetWidth;
  canvas.height = 160;
  ctx = canvas.getContext('2d');
  if (ctx) {
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 3;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
  }
}

function getPos(e: MouseEvent | Touch) {
  const canvas = canvasRef.value;
  if (!canvas) return { x: 0, y: 0 };
  const rect = canvas.getBoundingClientRect();
  return { x: (e.clientX || (e as Touch).clientX) - rect.left, y: (e.clientY || (e as Touch).clientY) - rect.top };
}

function startDraw(e: MouseEvent) {
  isDrawing.value = true;
  const pos = getPos(e);
  ctx?.beginPath();
  ctx?.moveTo(pos.x, pos.y);
}

function draw(e: MouseEvent) {
  if (!isDrawing.value) return;
  const pos = getPos(e);
  ctx?.lineTo(pos.x, pos.y);
  ctx?.stroke();
}

function stopDraw() {
  isDrawing.value = false;
  ctx?.closePath();
}

function touchStart(e: TouchEvent) {
  isDrawing.value = true;
  const pos = getPos(e.touches[0]);
  ctx?.beginPath();
  ctx?.moveTo(pos.x, pos.y);
}

function touchMove(e: TouchEvent) {
  if (!isDrawing.value) return;
  const pos = getPos(e.touches[0]);
  ctx?.lineTo(pos.x, pos.y);
  ctx?.stroke();
}

function clearCanvas() {
  const canvas = canvasRef.value;
  if (!canvas || !ctx) return;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  submitted.value = false;
}

function submitSign() {
  submitted.value = true;
  // In production, upload the canvas image as base64
}

onMounted(() => {
  setupCanvas();
  window.addEventListener('resize', setupCanvas);
});
</script>