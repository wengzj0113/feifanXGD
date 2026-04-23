import { ref } from 'vue'

/**
 * QR码生成器
 * 使用Canvas生成二维码
 */
export function useQrCode() {
  const qrData = ref('')

  /**
   * 生成QR码
   * @param {string} data - 要编码的数据
   * @param {HTMLElement} canvas - Canvas元素
   * @param {Object} options - 配置选项
   */
  const generate = (data, canvas, options = {}) => {
    if (!canvas) return

    const defaultOptions = {
      width: 200,
      height: 200,
      colorDark: '#000000',
      colorLight: '#ffffff',
      correctLevel: 3 // H
    }

    const config = { ...defaultOptions, ...options }

    // 简单的QR码生成（使用canvas手动绘制）
    const ctx = canvas.getContext('2d')
    const size = config.width
    const cellSize = Math.floor(size / 25) // 简化版本，生成25x25矩阵

    canvas.width = size
    canvas.height = size

    // 白色背景
    ctx.fillStyle = config.colorLight
    ctx.fillRect(0, 0, size, size)

    // 生成简单的二维码图案（演示用）
    // 实际生产中应使用 qrcode.js 或 qrcode.vue 库
    const pattern = generateSimplePattern(data, 25)

    ctx.fillStyle = config.colorDark
    for (let y = 0; y < 25; y++) {
      for (let x = 0; x < 25; x++) {
        if (pattern[y] && pattern[y][x]) {
          ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize)
        }
      }
    }

    qrData.value = data
  }

  /**
   * 生成简单的QR码图案（简化版，用于演示）
   */
  const generateSimplePattern = (data, size) => {
    const pattern = []
    for (let y = 0; y < size; y++) {
      pattern[y] = []
      for (let x = 0; x < size; x++) {
        // 定位图案（左上、右上、左下）
        if (isPositionPattern(x, y, size)) {
          pattern[y][x] = true
        } else {
          // 数据区域：使用简单的哈希生成
          const hash = simpleHash(data + x + y)
          pattern[y][x] = hash % 3 !== 0
        }
      }
    }
    return pattern
  }

  /**
   * 检查是否为定位图案位置
   */
  const isPositionPattern = (x, y, size) => {
    // 左上角7x7
    if (x < 7 && y < 7) return true
    // 右上角7x7
    if (x >= size - 7 && y < 7) return true
    // 左下角7x7
    if (x < 7 && y >= size - 7) return true
    return false
  }

  /**
   * 简单哈希函数
   */
  const simpleHash = (str) => {
    let hash = 0
    for (let i = 0; i < str.length; i++) {
      hash = ((hash << 5) - hash) + str.charCodeAt(i)
      hash = hash & hash
    }
    return Math.abs(hash)
  }

  /**
   * 下载QR码为图片
   */
  const download = (canvas, filename = 'qrcode.png') => {
    if (!canvas) return

    const link = document.createElement('a')
    link.download = filename
    link.href = canvas.toDataURL('image/png')
    link.click()
  }

  return {
    qrData,
    generate,
    download
  }
}
