<template>
  <div class="print-page">
    <el-card class="print-card" v-if="!isPrinting">
      <template #header>
        <span>部件标签打印</span>
      </template>

      <el-form :model="form" label-width="100px">
        <el-form-item label="部件编号">
          <el-input v-model="form.partCode" placeholder="输入部件编号或扫码">
            <template #append>
              <el-button @click="searchPart">查询</el-button>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="打印数量">
          <el-input-number v-model="form.quantity" :min="1" :max="100" />
        </el-form-item>
      </el-form>

      <el-divider />

      <div v-if="labelData" class="label-preview">
        <h4>标签预览</h4>
        <div class="label-container" ref="labelRef">
          <div class="label-item" v-for="n in form.quantity" :key="n">
            <div class="label-header">部件标签</div>
            <div class="label-body">
              <div class="label-row">
                <span class="label-label">部件编号:</span>
                <span class="label-value">{{ labelData.part_code }}</span>
              </div>
              <div class="label-row">
                <span class="label-label">部件名称:</span>
                <span class="label-value">{{ labelData.part_name }}</span>
              </div>
              <div class="label-row">
                <span class="label-label">规格:</span>
                <span class="label-value">{{ labelData.spec }}</span>
              </div>
              <div class="qr-code">
                <div class="qr-placeholder">QR: {{ labelData.qr_data }}</div>
              </div>
            </div>
          </div>
        </div>

        <div class="print-actions">
          <el-button type="primary" @click="handlePrint">
            <el-icon><Printer /></el-icon>
            打印标签
          </el-button>
          <el-button @click="labelData = null">清除</el-button>
        </div>
      </div>

      <el-empty v-else description="请输入部件编号查询" />
    </el-card>

    <!-- 打印专用区域 -->
    <div v-show="isPrinting" class="print-only">
      <div class="print-label-sheet">
        <div class="print-label-item" v-for="n in form.quantity" :key="n">
          <div class="print-title">部件标签</div>
          <div class="print-row">
            <span class="print-label">部件编号:</span>
            <span class="print-value">{{ labelData?.part_code }}</span>
          </div>
          <div class="print-row">
            <span class="print-label">部件名称:</span>
            <span class="print-value">{{ labelData?.part_name }}</span>
          </div>
          <div class="print-row">
            <span class="print-label">规格:</span>
            <span class="print-value">{{ labelData?.spec }}</span>
          </div>
          <div class="print-qr">
            <canvas ref="qrCanvas" width="100" height="100"></canvas>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Printer } from '@element-plus/icons-vue'
import request from '@/api/request'

const form = reactive({
  partCode: '',
  quantity: 1
})

const labelData = ref(null)
const isPrinting = ref(false)
const labelRef = ref(null)
const qrCanvas = ref(null)

// 查询部件
const searchPart = async () => {
  if (!form.partCode) {
    ElMessage.warning('请输入部件编号')
    return
  }
  try {
    // 先查询部件列表获取ID
    const res = await request.get('/part/list', { params: { part_code: form.partCode } })
    const data = res.data || res
    if (data.list && data.list.length > 0) {
      const part = data.list.find(p => p.part_code === form.partCode) || data.list[0]
      const labelRes = await request.get(`/print/part/${part.id}`)
      labelData.value = labelRes.data || labelRes
      drawQRCode(labelData.value.qr_data)
    } else {
      ElMessage.error('部件不存在')
    }
  } catch (error) {
    ElMessage.error('查询失败')
  }
}

// 绘制二维码（简化的模拟二维码）
const drawQRCode = (text) => {
  nextTick(() => {
    if (qrCanvas.value) {
      const ctx = qrCanvas.value.getContext('2d')
      ctx.fillStyle = 'white'
      ctx.fillRect(0, 0, 100, 100)
      ctx.fillStyle = 'black'
      // 简化的QR码图案
      for (let i = 0; i < 10; i++) {
        for (let j = 0; j < 10; j++) {
          if (Math.random() > 0.5) {
            ctx.fillRect(i * 10, j * 10, 10, 10)
          }
        }
      }
      // 三个定位角
      ctx.fillRect(0, 0, 30, 30)
      ctx.fillRect(70, 0, 30, 30)
      ctx.fillRect(0, 70, 30, 30)
      ctx.fillStyle = 'white'
      ctx.fillRect(5, 5, 20, 20)
      ctx.fillRect(75, 5, 20, 20)
      ctx.fillRect(5, 75, 20, 20)
    }
  })
}

// 打印
const handlePrint = () => {
  if (!labelData.value) {
    ElMessage.warning('请先查询标签数据')
    return
  }
  isPrinting.value = true
  nextTick(() => {
    window.print()
    isPrinting.value = false
  })
}
</script>

<style scoped>
.print-page {
  padding: 20px;
}

.print-card {
  max-width: 600px;
  margin: 0 auto;
}

.label-preview {
  margin-top: 20px;
}

.label-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 20px;
  margin: 20px 0;
}

.label-item {
  width: 250px;
  border: 1px solid #ccc;
  border-radius: 4px;
  padding: 12px;
  background: #fafafa;
}

.label-header {
  text-align: center;
  font-weight: bold;
  font-size: 14px;
  border-bottom: 2px solid #333;
  padding-bottom: 8px;
  margin-bottom: 12px;
}

.label-row {
  display: flex;
  margin-bottom: 6px;
}

.label-label {
  width: 70px;
  color: #666;
  font-size: 12px;
}

.label-value {
  flex: 1;
  font-weight: 500;
  font-size: 12px;
}

.qr-code {
  text-align: center;
  margin-top: 12px;
  padding: 8px;
  border: 1px dashed #ccc;
}

.qr-placeholder {
  color: #999;
  font-size: 10px;
}

.print-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 20px;
}

/* 打印专用样式 */
@media print {
  .print-card,
  .print-actions {
    display: none !important;
  }

  .print-only {
    display: block !important;
  }
}

.print-only {
  display: none;
}

.print-label-sheet {
  width: 210mm;
  min-height: 297mm;
  padding: 10mm;
  margin: 0 auto;
  background: white;
}

.print-label-item {
  width: 70mm;
  height: 40mm;
  border: 1px solid #000;
  padding: 4mm;
  margin: 0 auto;
  margin-bottom: 5mm;
  position: relative;
}

.print-title {
  text-align: center;
  font-weight: bold;
  font-size: 12pt;
  border-bottom: 1pt solid #000;
  padding-bottom: 2mm;
  margin-bottom: 2mm;
}

.print-row {
  display: flex;
  margin-bottom: 2mm;
  font-size: 9pt;
}

.print-label {
  width: 22mm;
  color: #333;
}

.print-value {
  flex: 1;
  font-weight: 500;
}

.print-qr {
  position: absolute;
  right: 4mm;
  bottom: 4mm;
  width: 20mm;
  height: 20mm;
}

.print-qr canvas {
  width: 100%;
  height: 100%;
}
</style>
