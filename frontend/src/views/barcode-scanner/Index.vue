<template>
  <div class="barcode-scanner-page">
    <el-card class="scanner-card">
      <template #header>
        <div class="card-header">
          <span class="title">条码扫描</span>
          <el-tag :type="isOnline ? 'success' : 'danger'" size="small">
            {{ isOnline ? '在线' : '离线' }}
          </el-tag>
        </div>
      </template>

      <BarcodeScanner
        ref="scannerRef"
        title="扫码识别"
        placeholder="扫描或输入条码..."
        :show-history="true"
        :show-config="showConfig"
        :max-history="20"
        :auto-focus="true"
        @scan="handleScan"
        @success="handleSuccess"
        @error="handleError"
        @clear="handleClear"
      />
    </el-card>

    <!-- 扫描结果展示 -->
    <el-card v-if="currentResult" class="result-card">
      <template #header>
        <div class="card-header">
          <span class="title">扫描结果</span>
          <el-tag :type="getResultTagType(currentResult.type)">
            {{ currentResult.typeName }}
          </el-tag>
        </div>
      </template>

      <div class="result-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="条码内容">
            <el-tag type="info">{{ currentResult.code }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="条码类型">
            {{ currentResult.typeName }}
          </el-descriptions-item>
          <el-descriptions-item label="可搜索">
            <el-tag :type="currentResult.searchable ? 'success' : 'info'" size="small">
              {{ currentResult.searchable ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 关联数据 -->
        <div v-if="currentResult.data" class="data-section">
          <h4>解析数据</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item
              v-for="(value, key) in currentResult.data"
              :key="key"
              :label="formatKey(key)"
            >
              {{ value }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <el-button
            v-if="currentResult.searchable"
            type="primary"
            @click="handleSearch"
          >
            <el-icon><Search /></el-icon>
            查询详情
          </el-button>
          <el-button @click="handleCopy">
            <el-icon><DocumentCopy /></el-icon>
            复制条码
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 支持的条码类型说明 -->
    <el-card class="info-card">
      <template #header>
        <span class="title">支持的条码类型</span>
      </template>

      <el-row :gutter="16">
        <el-col :span="8" v-for="type in supportedTypes" :key="type.code">
          <div class="type-item">
            <el-tag :type="type.color" size="small">{{ type.name }}</el-tag>
            <p class="type-desc">{{ type.desc }}</p>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, DocumentCopy } from '@element-plus/icons-vue'
import BarcodeScanner from '@/components/common/BarcodeScanner.vue'
import { BARCODE_TYPES } from '@/utils/barcode'

const router = useRouter()
const scannerRef = ref(null)
const currentResult = ref(null)
const isOnline = ref(navigator.onLine)
const showConfig = ref(false)

// 支持的条码类型
const supportedTypes = [
  { code: 'wo', name: '工单', desc: 'WO开头，如 WO20260401', color: 'primary' },
  { code: 'item', name: '单品', desc: 'WO日期-序号，如 WO20260401-001', color: 'success' },
  { code: 'sn', name: '序列号', desc: 'SN开头，如 SN123456', color: 'warning' },
  { code: 'part', name: '部件', desc: 'PART开头，如 PART-001', color: 'info' },
  { code: 'equipment', name: '设备', desc: 'EQ开头，如 EQ-001', color: '' },
  { code: 'ean13', name: 'EAN-13', desc: '13位数字商品码', color: 'danger' }
]

// 处理扫码事件
function handleScan(result) {
  currentResult.value = result
}

// 处理成功事件
function handleSuccess(result) {
  ElMessage.success(`识别成功：${result.typeName} - ${result.code}`)
}

// 处理错误事件
function handleError(error) {
  ElMessage.error(`扫码失败：${error.message}`)
}

// 处理清空事件
function handleClear() {
  currentResult.value = null
}

// 获取结果标签类型
function getResultTagType(type) {
  const typeMap = {
    'wo': 'primary',
    'item': 'success',
    'sn': 'warning',
    'part': 'info',
    'equipment': '',
    [BARCODE_TYPES.EAN_13]: 'danger',
    [BARCODE_TYPES.UNKNOWN]: 'info'
  }
  return typeMap[type] || 'info'
}

// 格式化键名
function formatKey(key) {
  const keyMap = {
    'woCode': '工单编码',
    'serialNo': '序列号',
    'sequence': '序号',
    'partCode': '部件编码',
    'equipmentCode': '设备编码',
    'ean13': 'EAN-13码',
    'valid': '校验结果',
    'raw': '原始数据'
  }
  return keyMap[key] || key
}

// 查询详情
function handleSearch() {
  if (!currentResult.value?.searchParams) return

  const { type, code } = currentResult.value.searchParams

  switch (type) {
    case 'workOrder':
      router.push(`/work-order/${code}`)
      break
    case 'item':
      router.push({ path: '/trace', query: { code } })
      break
    case 'serialNo':
      router.push({ path: '/trace', query: { sn: code } })
      break
    case 'part':
      router.push(`/part?code=${code}`)
      break
    case 'equipment':
      router.push(`/equipment?code=${code}`)
      break
    default:
      ElMessage.info('该类型暂不支持查询')
  }
}

// 复制条码
function handleCopy() {
  if (!currentResult.value?.code) return

  navigator.clipboard.writeText(currentResult.value.code)
    .then(() => {
      ElMessage.success('已复制到剪贴板')
    })
    .catch(() => {
      ElMessage.error('复制失败')
    })
}

// 监听网络状态
window.addEventListener('online', () => {
  isOnline.value = true
})

window.addEventListener('offline', () => {
  isOnline.value = false
})
</script>

<style scoped>
.barcode-scanner-page {
  max-width: 1000px;
  margin: 0 auto;
}

.scanner-card,
.result-card,
.info-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title {
  font-weight: 600;
  font-size: 16px;
}

.result-content {
  padding: 10px 0;
}

.data-section {
  margin-top: 20px;
}

.data-section h4 {
  margin-bottom: 10px;
  font-size: 14px;
  color: #606266;
}

.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

.type-item {
  text-align: center;
  padding: 10px;
}

.type-desc {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}
</style>
