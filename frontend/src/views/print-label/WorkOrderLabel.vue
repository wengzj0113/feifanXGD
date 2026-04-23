<template>
  <div class="print-page">
    <el-card class="print-card" v-if="!isPrinting">
      <template #header>
        <span>工单标签打印</span>
      </template>

      <el-form :model="form" label-width="100px">
        <el-form-item label="工单号">
          <el-input v-model="form.woCode" placeholder="输入工单号或扫码">
            <template #append>
              <el-button @click="searchWorkOrder">查询</el-button>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="设备序列号">
          <el-input v-model="form.deviceSerial" placeholder="输入设备序列号">
            <template #append>
              <el-button @click="searchBySerial">查询</el-button>
            </template>
          </el-input>
        </el-form-item>
      </el-form>

      <el-divider />

      <div v-if="labelData" class="label-preview">
        <h4>标签预览</h4>
        <div class="label-container" ref="labelRef">
          <div class="label-item">
            <div class="label-header">工单标签</div>
            <div class="label-body">
              <div class="label-row">
                <span class="label-label">工单号:</span>
                <span class="label-value">{{ labelData.wo_code }}</span>
              </div>
              <div class="label-row">
                <span class="label-label">设备序列号:</span>
                <span class="label-value highlight">{{ labelData.device_serial }}</span>
              </div>
              <div class="label-row">
                <span class="label-label">设备类型:</span>
                <span class="label-value">{{ labelData.device_type }}</span>
              </div>
              <div class="label-row">
                <span class="label-label">数量:</span>
                <span class="label-value">{{ labelData.quantity }}</span>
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

      <el-empty v-else description="请输入工单号或设备序列号查询" />
    </el-card>

    <!-- 打印专用区域 -->
    <div v-show="isPrinting" class="print-only">
      <div class="print-label-sheet">
        <div class="print-label-item">
          <div class="print-title">工单标签</div>
          <div class="print-row">
            <span class="print-label">工单号:</span>
            <span class="print-value">{{ labelData?.wo_code }}</span>
          </div>
          <div class="print-row">
            <span class="print-label">设备序列号:</span>
            <span class="print-value serial">{{ labelData?.device_serial }}</span>
          </div>
          <div class="print-row">
            <span class="print-label">设备类型:</span>
            <span class="print-value">{{ labelData?.device_type }}</span>
          </div>
          <div class="print-row">
            <span class="print-label">数量:</span>
            <span class="print-value">{{ labelData?.quantity }}</span>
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
  woCode: '',
  deviceSerial: ''
})

const labelData = ref(null)
const isPrinting = ref(false)
const labelRef = ref(null)
const qrCanvas = ref(null)

// 查询工单
const searchWorkOrder = async () => {
  if (!form.woCode) {
    ElMessage.warning('请输入工单号')
    return
  }
  try {
    // 先查询工单列表获取ID
    const res = await request.get('/workOrder/list', { params: { wo_code: form.woCode } })
    const data = res.data || res
    if (data.list && data.list.length > 0) {
      const woId = data.list[0].id
      const labelRes = await request.get(`/print/workOrder/${woId}`)
      labelData.value = labelRes.data || labelRes
      drawQRCode(labelData.value.qr_data)
    } else {
      ElMessage.error('工单不存在')
    }
  } catch (error) {
    ElMessage.error('查询失败')
  }
}

// 按序列号查询
const searchBySerial = async () => {
  if (!form.deviceSerial) {
    ElMessage.warning('请输入设备序列号')
    return
  }
  try {
    const res = await request.get(`/print/deviceSerial/${form.deviceSerial}`)
    labelData.value = res.data || res
    form.woCode = labelData.value.wo_code
    drawQRCode(labelData.value.qr_data)
  } catch (error) {
    ElMessage.error('设备不存在')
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
  justify-content: center;
  margin: 20px 0;
}

.label-item {
  width: 300px;
  border: 1px solid #ccc;
  border-radius: 4px;
  padding: 15px;
  background: #fafafa;
}

.label-header {
  text-align: center;
  font-weight: bold;
  font-size: 16px;
  border-bottom: 2px solid #333;
  padding-bottom: 10px;
  margin-bottom: 15px;
}

.label-row {
  display: flex;
  margin-bottom: 8px;
}

.label-label {
  width: 80px;
  color: #666;
}

.label-value {
  flex: 1;
  font-weight: 500;
}

.label-value.highlight {
  color: #409eff;
  font-size: 14px;
}

.qr-code {
  text-align: center;
  margin-top: 15px;
  padding: 10px;
  border: 1px dashed #ccc;
}

.qr-placeholder {
  color: #999;
  font-size: 12px;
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
  width: 80mm;
  height: 50mm;
  border: 1px solid #000;
  padding: 5mm;
  margin: 0 auto;
  position: relative;
}

.print-title {
  text-align: center;
  font-weight: bold;
  font-size: 14pt;
  border-bottom: 1pt solid #000;
  padding-bottom: 2mm;
  margin-bottom: 3mm;
}

.print-row {
  display: flex;
  margin-bottom: 2mm;
  font-size: 10pt;
}

.print-label {
  width: 25mm;
  color: #333;
}

.print-value {
  flex: 1;
  font-weight: 500;
}

.print-value.serial {
  font-size: 12pt;
  color: #000;
}

.print-qr {
  position: absolute;
  right: 5mm;
  bottom: 5mm;
  width: 25mm;
  height: 25mm;
}

.print-qr canvas {
  width: 100%;
  height: 100%;
}
</style>
