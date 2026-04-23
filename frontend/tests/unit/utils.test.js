import { describe, it, expect } from 'vitest'
import { formatDate, formatDateTime, parseDate, isOverdue, getDaysBetween } from '@/utils/index.js'
import {
  DEVICE_TYPES,
  WORK_ORDER_STATUS,
  PROCESS_STATUS,
  DEBUG_TYPES,
  DEBUG_RESULTS,
  REPORT_TYPES,
  PRIORITIES,
  PART_TYPES
} from '@/utils/const.js'

describe('Utils Tests', () => {
  describe('formatDate', () => {
    it('should format date correctly', () => {
      const date = new Date('2026-04-12')
      const result = formatDate(date, 'YYYY-MM-DD')
      expect(result).toBe('2026-04-12')
    })

    it('should return empty string for null date', () => {
      const result = formatDate(null)
      expect(result).toBe('')
    })

    it('should format with different format patterns', () => {
      const date = new Date('2026-04-12T10:30:00')
      expect(formatDate(date, 'YYYY/MM/DD')).toBe('2026/04/12')
      expect(formatDate(date, 'DD-MM-YYYY')).toBe('12-04-2026')
    })
  })

  describe('formatDateTime', () => {
    it('should format datetime with default format', () => {
      const date = new Date('2026-04-12T10:30:45')
      const result = formatDateTime(date)
      expect(result).toBe('2026-04-12 10:30:45')
    })

    it('should return empty string for null date', () => {
      const result = formatDateTime(null)
      expect(result).toBe('')
    })
  })

  describe('parseDate', () => {
    it('should parse date string to Date object', () => {
      const result = parseDate('2026-04-12')
      expect(result).toBeInstanceOf(Date)
      expect(result.getFullYear()).toBe(2026)
    })

    it('should return null for null input', () => {
      const result = parseDate(null)
      expect(result).toBeNull()
    })
  })

  describe('isOverdue', () => {
    it('should return true for past dates', () => {
      const pastDate = new Date('2020-01-01')
      expect(isOverdue(pastDate)).toBe(true)
    })

    it('should return false for future dates', () => {
      const futureDate = new Date('2030-01-01')
      expect(isOverdue(futureDate)).toBe(false)
    })

    it('should return false for null date', () => {
      expect(isOverdue(null)).toBe(false)
    })
  })

  describe('getDaysBetween', () => {
    it('should calculate days between two dates', () => {
      const start = '2026-04-01'
      const end = '2026-04-10'
      expect(getDaysBetween(start, end)).toBe(9)
    })

    it('should return negative for reversed dates', () => {
      const start = '2026-04-10'
      const end = '2026-04-01'
      expect(getDaysBetween(start, end)).toBe(-9)
    })
  })
})

describe('Constants Tests', () => {
  describe('DEVICE_TYPES', () => {
    it('should have correct device types', () => {
      expect(DEVICE_TYPES).toHaveLength(3)
      expect(DEVICE_TYPES[0].value).toBe('formation_cycling')
      expect(DEVICE_TYPES[0].label).toBe('化成分容设备')
    })

    it('should have testing device type', () => {
      const testingType = DEVICE_TYPES.find(t => t.value === 'testing')
      expect(testingType).toBeDefined()
      expect(testingType.label).toBe('检测设备')
    })
  })

  describe('WORK_ORDER_STATUS', () => {
    it('should have all work order statuses', () => {
      expect(WORK_ORDER_STATUS).toHaveLength(9)
      expect(WORK_ORDER_STATUS[0].value).toBe(0)
      expect(WORK_ORDER_STATUS[0].label).toBe('待设计')
    })

    it('should have correct status values', () => {
      const statuses = WORK_ORDER_STATUS.map(s => s.value)
      expect(statuses).toContain(0) // 待设计
      expect(statuses).toContain(6) // 调试合格
      expect(statuses).toContain(8) // 已交付
    })
  })

  describe('PROCESS_STATUS', () => {
    it('should have process statuses', () => {
      expect(PROCESS_STATUS).toHaveLength(4)
      expect(PROCESS_STATUS[0].label).toBe('未开始')
      expect(PROCESS_STATUS[1].label).toBe('进行中')
      expect(PROCESS_STATUS[2].label).toBe('已完成')
      expect(PROCESS_STATUS[3].label).toBe('异常')
    })
  })

  describe('PRIORITIES', () => {
    it('should have priority levels', () => {
      expect(PRIORITIES).toHaveLength(3)
      expect(PRIORITIES[0].label).toBe('低')
      expect(PRIORITIES[1].label).toBe('中')
      expect(PRIORITIES[2].label).toBe('高')
    })
  })

  describe('DEBUG_TYPES', () => {
    it('should have all debug types', () => {
      expect(DEBUG_TYPES).toHaveLength(4)
      expect(DEBUG_TYPES.find(t => t.value === 'initial').label).toBe('初调')
      expect(DEBUG_TYPES.find(t => t.value === 'aging').label).toBe('老化测试')
      expect(DEBUG_TYPES.find(t => t.value === 'fine').label).toBe('精调')
      expect(DEBUG_TYPES.find(t => t.value === 'check').label).toBe('校验')
    })
  })

  describe('DEBUG_RESULTS', () => {
    it('should have debug results', () => {
      expect(DEBUG_RESULTS).toHaveLength(3)
      expect(DEBUG_RESULTS.find(t => t.value === 'pass').label).toBe('合格')
      expect(DEBUG_RESULTS.find(t => t.value === 'fail').label).toBe('不合格')
      expect(DEBUG_RESULTS.find(t => t.value === 'pending').label).toBe('待整改')
    })
  })

  describe('PART_TYPES', () => {
    it('should have part types', () => {
      expect(PART_TYPES).toHaveLength(3)
      expect(PART_TYPES.find(t => t.value === 'purchased').label).toBe('采购件')
      expect(PART_TYPES.find(t => t.value === 'self_made').label).toBe('自制件')
      expect(PART_TYPES.find(t => t.value === 'standard').label).toBe('标准件')
    })
  })
})
