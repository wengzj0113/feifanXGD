/**
 * 条码工具模块
 * @description 支持多种条码格式的识别、解析和校验
 * @module utils/barcode
 */

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

/** 支持的条码类型 */
export const BARCODE_TYPES = {
  CODE_128: 'code128',
  CODE_39: 'code39',
  EAN_13: 'ean13',
  QR_CODE: 'qrcode',
  DATA_MATRIX: 'datamatrix',
  UNKNOWN: 'unknown',
}

/** 内部前缀映射表 */
const PREFIX_MAP = Object.freeze({
  WO: 'wo',       // 工单
  SN: 'sn',       // 序列号
  PART: 'part',   // 部件
  EQ: 'equipment', // 设备
  PO: 'purchase', // 采购单
})

/** 内部类型的展示名称 */
const TYPE_NAMES = Object.freeze({
  wo: '工单',
  item: '单品',
  sn: '序列号',
  part: '部件',
  equipment: '设备',
  purchase: '采购单',
  [BARCODE_TYPES.CODE_128]: 'Code128',
  [BARCODE_TYPES.CODE_39]: 'Code39',
  [BARCODE_TYPES.EAN_13]: 'EAN-13',
  [BARCODE_TYPES.QR_CODE]: '二维码',
  [BARCODE_TYPES.DATA_MATRIX]: 'DataMatrix',
  [BARCODE_TYPES.UNKNOWN]: '未知',
})

// ---------------------------------------------------------------------------
// Validation helpers
// ---------------------------------------------------------------------------

/**
 * @param {unknown} code
 * @returns {code is string}
 */
function isString(code) {
  return typeof code === 'string'
}

/**
 * @param {unknown} code
 * @returns {boolean}
 */
function isNonEmptyString(code) {
  return isString(code) && code.trim().length > 0
}

// ---------------------------------------------------------------------------
// Core functions
// ---------------------------------------------------------------------------

/**
 * 识别条码类型
 * @param {unknown} code - 条码原始内容
 * @returns {string} 条码类型标识符
 */
export function identifyBarcodeType(code) {
  if (!isNonEmptyString(code)) return BARCODE_TYPES.UNKNOWN

  // 1. 前缀匹配
  for (const [prefix, type] of Object.entries(PREFIX_MAP)) {
    if (code.startsWith(prefix)) return type
  }

  // 2. 单品序列号：WO20260401-001
  if (/^WO\d{8}-\d+$/.test(code)) return 'item'

  // 3. EAN-13 纯数字格式
  if (/^\d{13}$/.test(code)) return BARCODE_TYPES.EAN_13

  // 4. 二维码 heuristic：超过 50 字符或包含连续 3+ 字母
  if (code.length > 50 || /[a-zA-Z]{3,}/.test(code)) {
    return BARCODE_TYPES.QR_CODE
  }

  return BARCODE_TYPES.UNKNOWN
}

/**
 * 获取类型的展示名称
 * @param {string} type
 * @returns {string}
 */
function getTypeName(type) {
  return TYPE_NAMES[type] ?? type
}

/**
 * 解析条码内容，提取结构化信息
 * @param {unknown} code - 条码原始内容
 * @returns {{ code: string, type: string, typeName: string, data: Record<string, unknown> }}
 * @throws {TypeError} 当 code 不是非空字符串时
 */
export function parseBarcode(code) {
  if (!isNonEmptyString(code)) {
    throw new TypeError('parseBarcode: code must be a non-empty string')
  }

  const type = identifyBarcodeType(code)

  /** @type {Record<string, unknown>} */
  let data

  switch (type) {
    case 'wo':
      data = { woCode: code }
      break
    case 'item': {
      const dashIdx = code.lastIndexOf('-')
      data = {
        woCode: code.substring(0, dashIdx),
        serialNo: code,
        sequence: parseInt(code.substring(dashIdx + 1), 10),
      }
      break
    }
    case 'sn':
      data = { serialNo: code.substring(2) }
      break
    case 'part':
      data = { partCode: code.substring(4) }
      break
    case 'equipment':
      data = { equipmentCode: code }
      break
    case 'purchase':
      data = { purchaseOrderCode: code }
      break
    case BARCODE_TYPES.EAN_13:
      data = { ean13: code, valid: validateEAN13(code) }
      break
    default:
      data = { raw: code }
  }

  return {
    code,
    type,
    typeName: getTypeName(type),
    data,
  }
}

// ---------------------------------------------------------------------------
// EAN-13
// ---------------------------------------------------------------------------

/**
 * 校验 EAN-13 条码的校验位
 * @param {unknown} code
 * @returns {boolean}
 */
export function validateEAN13(code) {
  if (!isString(code) || code.length !== 13 || !/^\d+$/.test(code)) {
    return false
  }
  const digits = /** @type {number[]} */ (
    code.split('').map(Number)
  )
  const sum = digits.slice(0, 12).reduce(
    (acc, d, i) => acc + d * (i % 2 === 0 ? 1 : 3),
    0,
  )
  const checkDigit = (10 - (sum % 10)) % 10
  return checkDigit === digits[12]
}

/**
 * 为 12 位数字生成 EAN-13 校验位
 * @param {unknown} code
 * @returns {string} 完整的 13 位 EAN-13 码
 * @throws {Error} 当输入不是 12 位数字时
 */
export function generateEAN13CheckDigit(code) {
  if (!isString(code) || code.length !== 12 || !/^\d+$/.test(code)) {
    throw new Error('generateEAN13CheckDigit: expects a 12-digit string')
  }
  const digits = /** @type {number[]} */ (code.split('').map(Number))
  const sum = digits.reduce(
    (acc, d, i) => acc + d * (i % 2 === 0 ? 1 : 3),
    0,
  )
  const checkDigit = (10 - (sum % 10)) % 10
  return code + checkDigit
}

// ---------------------------------------------------------------------------
// Scan result
// ---------------------------------------------------------------------------

/**
 * 可搜索的类型白名单
 * @type {readonly string[]}
 */
const SEARCHABLE_TYPES = /** @type {const} */ (['wo', 'item', 'sn', 'part', 'equipment'])

/**
 * 判断某种条码类型是否可用于搜索
 * @param {string} type
 * @returns {boolean}
 */
function canSearch(type) {
  return SEARCHABLE_TYPES.includes(type)
}

/**
 * 根据解析结果构建搜索参数
 * @param {{ type: string, code: string, data: Record<string, unknown> }} parsed
 * @returns {{ type: string, code: string }}
 */
function getSearchParams(parsed) {
  switch (parsed.type) {
    case 'wo':
      return { type: 'workOrder', code: /** @type {string} */ (parsed.data.woCode) }
    case 'item':
      return { type: 'item', code: /** @type {string} */ (parsed.data.serialNo) }
    case 'sn':
      return { type: 'serialNo', code: /** @type {string} */ (parsed.data.serialNo) }
    case 'part':
      return { type: 'part', code: /** @type {string} */ (parsed.data.partCode) }
    case 'equipment':
      return { type: 'equipment', code: /** @type {string} */ (parsed.data.equipmentCode) }
    default:
      return { type: 'raw', code: parsed.code }
  }
}

/**
 * 处理扫码结果，返回包含搜索元数据的完整对象
 * @param {unknown} code - 扫码内容
 * @returns {{ code: string, type: string, typeName: string, data: Record<string, unknown>, searchable: boolean, searchParams: { type: string, code: string } }}
 */
export function processScanResult(code) {
  const parsed = parseBarcode(code)
  return {
    ...parsed,
    searchable: canSearch(parsed.type),
    searchParams: getSearchParams(parsed),
  }
}

// ---------------------------------------------------------------------------
// Config helpers
// ---------------------------------------------------------------------------

/**
 * 条码类型下拉选项
 * @returns {{ value: string, label: string }[]}
 */
export function getBarcodeTypeOptions() {
  return [
    { value: 'auto', label: '自动识别' },
    { value: BARCODE_TYPES.CODE_128, label: 'Code128' },
    { value: BARCODE_TYPES.CODE_39, label: 'Code39' },
    { value: BARCODE_TYPES.EAN_13, label: 'EAN-13' },
    { value: BARCODE_TYPES.QR_CODE, label: '二维码' },
    { value: BARCODE_TYPES.DATA_MATRIX, label: 'DataMatrix' },
  ]
}

/** 默认扫码配置 */
export const DEFAULT_BARCODE_CONFIG = Object.freeze({
  scanInterval: 500,
  autoSubmit: false,
  autoSubmitDelay: 1000,
  playSound: true,
  vibrate: true,
  highlightDuration: 2000,
})

export default {
  BARCODE_TYPES,
  identifyBarcodeType,
  parseBarcode,
  validateEAN13,
  generateEAN13CheckDigit,
  processScanResult,
  getBarcodeTypeOptions,
  DEFAULT_BARCODE_CONFIG,
}
