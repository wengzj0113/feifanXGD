<template>
  <div class="barcode-scanner">
    <div class="scanner-header" v-if="showHeader">
      <div class="scanner-title">
        <span class="icon">📷</span>
        <span>{{ title }}</span>
      </div>
      <div class="scanner-status">
        <span v-if="isOnline" class="status online">
          <span class="dot"></span>
          在线
        </span>
        <span v-else class="status offline">
          <span class="dot"></span>
          离线
        </span>
      </div>
    </div>

    <!-- 扫码输入区域 -->
    <div class="scan-input-wrapper">
      <input
        ref="inputRef"
        type="text"
        v-model="scanValue"
        :placeholder="placeholder"
        class="scan-input"
        :class="{ 'scanning': isScanning, 'success': scanSuccess, 'error': scanError }"
        @keydown.enter="handleScan"
        @input="handleInput"
        :disabled="disabled"
      />
      <button class="scan-btn" @click="handleScan" :disabled="disabled || !scanValue">
        <span v-if="isScanning" class="loading">⟳</span>
        <span v-else>扫码</span>
      </button>
      <button class="clear-btn" @click="handleClear" v-if="scanValue">
        ✕
      </button>
    </div>

    <!-- 扫描历史 -->
    <div class="scan-history" v-if="showHistory && history.length > 0">
      <div class="history-header">
        <span>扫描历史</span>
        <button class="clear-history" @click="clearHistory">清空</button>
      </div>
      <div class="history-list">
        <div
          v-for="(item, index) in history"
          :key="index"
          class="history-item"
          :class="getHistoryItemClass(item)"
          @click="handleHistoryClick(item)"
        >
          <div class="item-code">{{ item.code }}</div>
          <div class="item-info">
            <span class="item-type">{{ item.typeName }}</span>
            <span class="item-time">{{ formatTime(item.time) }}</span>
          </div>
          <div class="item-status" v-if="item.status">
            <span :class="item.status">{{ item.statusText }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 扫码结果 -->
    <div class="scan-result" v-if="lastResult">
      <div class="result-header">
        <span class="result-type" :class="lastResult.type">{{ lastResult.typeName }}</span>
        <span class="result-code">{{ lastResult.code }}</span>
      </div>
      <div class="result-data" v-if="lastResult.data">
        <div v-for="(value, key) in lastResult.data" :key="key" class="data-item">
          <span class="data-key">{{ key }}</span>
          <span class="data-value">{{ value }}</span>
        </div>
      </div>
    </div>

    <!-- 配置面板 -->
    <div class="config-panel" v-if="showConfig">
      <div class="config-item">
        <span class="config-label">扫码间隔</span>
        <input
          type="number"
          v-model.number="config.scanInterval"
          min="100"
          max="5000"
          step="100"
          class="config-input"
        /> ms
      </div>
      <div class="config-item">
        <span class="config-label">自动提交</span>
        <switch
          :checked="config.autoSubmit"
          @change="(e) => config.autoSubmit = e.detail.value"
        />
      </div>
      <div class="config-item">
        <span class="config-label">音效反馈</span>
        <switch
          :checked="config.playSound"
          @change="(e) => config.playSound = e.detail.value"
        />
      </div>
      <div class="config-item">
        <span class="config-label">震动反馈</span>
        <switch
          :checked="config.vibrate"
          @change="(e) => config.vibrate = e.detail.value"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import {
  processScanResult,
  identifyBarcodeType,
  DEFAULT_BARCODE_CONFIG,
  BARCODE_TYPES
} from '@/utils/barcode'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  title: {
    type: String,
    default: '条码扫描'
  },
  placeholder: {
    type: String,
    default: '请扫描或输入条码'
  },
  showHeader: {
    type: Boolean,
    default: true
  },
  showHistory: {
    type: Boolean,
    default: true
  },
  showConfig: {
    type: Boolean,
    default: false
  },
  maxHistory: {
    type: Number,
    default: 20
  },
  disabled: {
    type: Boolean,
    default: false
  },
  autoFocus: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['update:modelValue', 'scan', 'success', 'error', 'clear'])

const inputRef = ref(null)
const scanValue = ref(props.modelValue)
const isScanning = ref(false)
const scanSuccess = ref(false)
const scanError = ref(false)
const lastResult = ref(null)
const history = ref([])
const isOnline = ref(navigator.onLine)
const config = reactive({ ...DEFAULT_BARCODE_CONFIG })

// 监听v-model变化
watch(() => props.modelValue, (newVal) => {
  scanValue.value = newVal
})

watch(scanValue, (newVal) => {
  emit('update:modelValue', newVal)
})

// 自动聚焦
onMounted(() => {
  if (props.autoFocus && inputRef.value) {
    inputRef.value.focus()
  }

  // 监听网络状态
  window.addEventListener('online', handleOnline)
  window.addEventListener('offline', handleOffline)
})

onUnmounted(() => {
  window.removeEventListener('online', handleOnline)
  window.removeEventListener('offline', handleOffline)
})

function handleOnline() {
  isOnline.value = true
}

function handleOffline() {
  isOnline.value = false
}

// 处理输入
function handleInput() {
  scanSuccess.value = false
  scanError.value = false
}

// 处理扫码
async function handleScan() {
  if (!scanValue.value || isScanning.value) return

  isScanning.value = true

  try {
    const result = processScanResult(scanValue.value)

    // 播放反馈
    playFeedback(result)

    // 添加到历史
    addToHistory(result)

    // 更新状态
    scanSuccess.value = true
    scanError.value = false
    lastResult.value = result

    // 触发事件
    emit('scan', result)
    emit('success', result)

    // 自动提交
    if (config.autoSubmit) {
      setTimeout(() => {
        emit('submit', result)
      }, config.autoSubmitDelay)
    }

    // 清除输入
    setTimeout(() => {
      scanValue.value = ''
    }, config.highlightDuration)

  } catch (error) {
    scanError.value = true
    scanSuccess.value = false
    emit('error', error)
  } finally {
    isScanning.value = false
  }
}

// 处理清空
function handleClear() {
  scanValue.value = ''
  lastResult.value = null
  scanSuccess.value = false
  scanError.value = false
  emit('clear')

  if (inputRef.value) {
    inputRef.value.focus()
  }
}

// 添加到历史
function addToHistory(result) {
  const item = {
    ...result,
    time: Date.now()
  }

  history.value.unshift(item)

  // 限制历史长度
  if (history.value.length > props.maxHistory) {
    history.value.pop()
  }

  // 保存到本地存储
  try {
    localStorage.setItem('barcode_scan_history', JSON.stringify(history.value))
  } catch (e) {
    console.error('Save history failed:', e)
  }
}

// 加载历史
function loadHistory() {
  try {
    const saved = localStorage.getItem('barcode_scan_history')
    if (saved) {
      history.value = JSON.parse(saved)
    }
  } catch (e) {
    console.error('Load history failed:', e)
  }
}

// 清空历史
function clearHistory() {
  history.value = []
  localStorage.removeItem('barcode_scan_history')
}

// 处理历史点击
function handleHistoryClick(item) {
  scanValue.value = item.code
  handleScan()
}

// 获取历史项样式
function getHistoryItemClass(item) {
  return {
    success: item.type !== BARCODE_TYPES.UNKNOWN,
    error: item.type === BARCODE_TYPES.UNKNOWN
  }
}

// 格式化时间
function formatTime(timestamp) {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 播放反馈
function playFeedback(result) {
  // 音效
  if (config.playSound) {
    playBeep(result.type !== BARCODE_TYPES.UNKNOWN)
  }

  // 震动
  if (config.vibrate) {
    navigator.vibrate && navigator.vibrate(
      result.type !== BARCODE_TYPES.UNKNOWN ? 100 : [100, 50, 100]
    )
  }
}

// 播放提示音
function playBeep(success) {
  const audioContext = new (window.AudioContext || window.webkitAudioContext)()
  const oscillator = audioContext.createOscillator()
  const gainNode = audioContext.createGain()

  oscillator.connect(gainNode)
  gainNode.connect(audioContext.destination)

  oscillator.frequency.value = success ? 880 : 440
  oscillator.type = 'sine'
  gainNode.gain.value = 0.1

  oscillator.start()
  oscillator.stop(audioContext.currentTime + (success ? 0.1 : 0.3))
}

// 暴露方法
defineExpose({
  scan: handleScan,
  clear: handleClear,
  setConfig: (newConfig) => Object.assign(config, newConfig)
})

// 初始化
onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.barcode-scanner {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.scanner-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f5f5f5;
  border-radius: 8px 8px 0 0;
}

.scanner-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #333;
}

.icon {
  font-size: 18px;
}

.scanner-status .status {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.status .dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status.online .dot {
  background: #52c41a;
}

.status.offline .dot {
  background: #ff4d4f;
}

.status.online {
  color: #52c41a;
}

.status.offline {
  color: #ff4d4f;
}

.scan-input-wrapper {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: white;
  border: 2px solid #d9d9d9;
  border-radius: 8px;
  transition: border-color 0.3s;
}

.scan-input-wrapper:focus-within {
  border-color: #1890ff;
}

.scan-input-wrapper.scanning {
  border-color: #1890ff;
  background: #f0f9ff;
}

.scan-input-wrapper.success {
  border-color: #52c41a;
  background: #f6ffed;
}

.scan-input-wrapper.error {
  border-color: #ff4d4f;
  background: #fff2f0;
}

.scan-input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 16px;
  background: transparent;
}

.scan-input:disabled {
  background: #f5f5f5;
  color: #999;
}

.scan-btn {
  padding: 8px 16px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
}

.scan-btn:hover {
  background: #40a9ff;
}

.scan-btn:disabled {
  background: #d9d9d9;
  cursor: not-allowed;
}

.clear-btn {
  padding: 8px 12px;
  background: transparent;
  color: #999;
  border: none;
  cursor: pointer;
  font-size: 16px;
}

.clear-btn:hover {
  color: #666;
}

.loading {
  animation: rotate 1s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.scan-history {
  margin-top: 16px;
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
  font-weight: 500;
}

.clear-history {
  padding: 4px 8px;
  background: transparent;
  color: #999;
  border: none;
  cursor: pointer;
  font-size: 12px;
}

.clear-history:hover {
  color: #ff4d4f;
}

.history-list {
  max-height: 300px;
  overflow-y: auto;
}

.history-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background 0.2s;
}

.history-item:hover {
  background: #f5f5f5;
}

.history-item:last-child {
  border-bottom: none;
}

.item-code {
  flex: 1;
  font-family: monospace;
  font-size: 14px;
  color: #333;
}

.item-info {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #999;
}

.item-type {
  padding: 2px 6px;
  background: #e6f7ff;
  color: #1890ff;
  border-radius: 2px;
}

.history-item.error .item-type {
  background: #fff2f0;
  color: #ff4d4f;
}

.scan-result {
  margin-top: 16px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  border-left: 4px solid #52c41a;
}

.result-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.result-type {
  padding: 4px 8px;
  background: #52c41a;
  color: white;
  border-radius: 4px;
  font-size: 12px;
}

.result-type.wo { background: #1890ff; }
.result-type.sn { background: #722ed1; }
.result-type.part { background: #fa8c16; }
.result-type.equipment { background: #13c2c2; }

.result-code {
  font-family: monospace;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.result-data {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.data-item {
  display: flex;
  flex-direction: column;
  padding: 8px;
  background: #fafafa;
  border-radius: 4px;
}

.data-key {
  font-size: 12px;
  color: #999;
}

.data-value {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.config-panel {
  margin-top: 16px;
  padding: 16px;
  background: white;
  border-radius: 8px;
}

.config-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.config-item:last-child {
  border-bottom: none;
}

.config-label {
  font-size: 14px;
  color: #333;
}

.config-input {
  width: 80px;
  padding: 4px 8px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  text-align: center;
}
</style>
