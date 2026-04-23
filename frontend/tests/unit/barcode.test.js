/**
 * 条码工具测试
 */

import { describe, it, expect } from 'vitest'
import {
  BARCODE_TYPES,
  identifyBarcodeType,
  parseBarcode,
  validateEAN13,
  generateEAN13CheckDigit,
  processScanResult,
  getBarcodeTypeOptions,
  DEFAULT_BARCODE_CONFIG
} from '@/utils/barcode.js'

describe('Barcode Utils Tests', () => {
  describe('BARCODE_TYPES', () => {
    it('should have correct barcode type definitions', () => {
      expect(BARCODE_TYPES.CODE_128).toBe('code128')
      expect(BARCODE_TYPES.CODE_39).toBe('code39')
      expect(BARCODE_TYPES.EAN_13).toBe('ean13')
      expect(BARCODE_TYPES.QR_CODE).toBe('qrcode')
      expect(BARCODE_TYPES.DATA_MATRIX).toBe('datamatrix')
      expect(BARCODE_TYPES.UNKNOWN).toBe('unknown')
    })
  })

  describe('identifyBarcodeType', () => {
    it('should identify work order code (WO prefix)', () => {
      expect(identifyBarcodeType('WO20260412001')).toBe('wo')
      expect(identifyBarcodeType('WO12345')).toBe('wo')
    })

    it('should identify device serial (SN prefix)', () => {
      expect(identifyBarcodeType('SN20260412001')).toBe('sn')
      expect(identifyBarcodeType('SN12345')).toBe('sn')
    })

    it('should identify part code (PART prefix)', () => {
      expect(identifyBarcodeType('PART12345')).toBe('part')
    })

    it('should identify equipment code (EQ prefix)', () => {
      expect(identifyBarcodeType('EQ12345')).toBe('equipment')
    })

    it('should identify work order as WO type (prefix takes precedence over item pattern)', () => {
      // WO prefix is checked first, so all WO* codes return 'wo'
      expect(identifyBarcodeType('WO20260412-001')).toBe('wo')
      expect(identifyBarcodeType('WO20260412-999')).toBe('wo')
    })

    it('should identify EAN-13 format', () => {
      expect(identifyBarcodeType('5901234123457')).toBe('ean13')
    })

    it('should return unknown for short numeric codes', () => {
      expect(identifyBarcodeType('12345')).toBe('unknown')
    })

    it('should return qrcode for short alphabetic codes (3+ letters)', () => {
      // 3+ letters triggers QR code detection
      expect(identifyBarcodeType('ABC')).toBe('qrcode')
    })

    it('should return unknown for empty or null input', () => {
      expect(identifyBarcodeType('')).toBe('unknown')
      expect(identifyBarcodeType(null)).toBe('unknown')
    })
  })

  describe('validateEAN13', () => {
    it('should validate correct EAN-13 codes', () => {
      expect(validateEAN13('5901234123457')).toBe(true)
    })

    it('should reject invalid checksum', () => {
      expect(validateEAN13('5901234123456')).toBe(false)
    })

    it('should reject wrong length', () => {
      expect(validateEAN13('123456789012')).toBe(false)
      expect(validateEAN13('12345678901234')).toBe(false)
    })

    it('should reject non-numeric codes', () => {
      expect(validateEAN13('590123412345A')).toBe(false)
    })

    it('should reject empty or null', () => {
      expect(validateEAN13('')).toBe(false)
      expect(validateEAN13(null)).toBe(false)
    })
  })

  describe('generateEAN13CheckDigit', () => {
    it('should generate correct check digit', () => {
      const code12 = '590123412345'
      const fullCode = generateEAN13CheckDigit(code12)
      expect(fullCode.length).toBe(13)
      expect(validateEAN13(fullCode)).toBe(true)
    })

    it('should reject invalid input length', () => {
      expect(() => generateEAN13CheckDigit('123')).toThrow()
    })
  })

  describe('processScanResult', () => {
    it('should return searchable for work order', () => {
      const result = processScanResult('WO20260412001')
      expect(result.searchable).toBe(true)
    })

    it('should return searchable for part', () => {
      const result = processScanResult('PART12345')
      expect(result.searchable).toBe(true)
    })
  })

  describe('DEFAULT_BARCODE_CONFIG', () => {
    it('should have correct default values', () => {
      expect(DEFAULT_BARCODE_CONFIG.scanInterval).toBe(500)
      expect(DEFAULT_BARCODE_CONFIG.autoSubmit).toBe(false)
    })
  })
})
