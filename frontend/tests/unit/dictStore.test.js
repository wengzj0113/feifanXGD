import { describe, it, expect, vi, beforeEach } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useDictStore } from '@/stores/dict.js'

describe('Dict Store Tests', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  describe('State', () => {
    it('should have device type map', () => {
      const store = useDictStore()
      expect(store.deviceTypeMap).toBeDefined()
      expect(store.deviceTypeMap.formation_cycling).toBe('化成分容设备')
      expect(store.deviceTypeMap.testing).toBe('检测设备')
    })

    it('should have work order status map', () => {
      const store = useDictStore()
      expect(store.workOrderStatusMap).toBeDefined()
      expect(store.workOrderStatusMap[0].name).toBe('待设计')
      expect(store.workOrderStatusMap[6].name).toBe('调试合格')
    })

    it('should have debug type map', () => {
      const store = useDictStore()
      expect(store.debugTypeMap).toBeDefined()
      expect(store.debugTypeMap.initial).toBe('初调')
      expect(store.debugTypeMap.aging).toBe('老化测试')
    })
  })

  describe('Getters', () => {
    it('should get device type name', () => {
      const store = useDictStore()
      expect(store.getDeviceTypeName('formation_cycling')).toBe('化成分容设备')
      expect(store.getDeviceTypeName('testing')).toBe('检测设备')
      expect(store.getDeviceTypeName('unknown')).toBe('unknown')
    })

    it('should get work order status name', () => {
      const store = useDictStore()
      expect(store.getWorkOrderStatusName(0)).toBe('待设计')
      expect(store.getWorkOrderStatusName(6)).toBe('调试合格')
      expect(store.getWorkOrderStatusName(99)).toBe('未知')
    })

    it('should get work order status type', () => {
      const store = useDictStore()
      expect(store.getWorkOrderStatusType(0)).toBe('info')
      expect(store.getWorkOrderStatusType(6)).toBe('success')
    })

    it('should get debug type name', () => {
      const store = useDictStore()
      expect(store.getDebugTypeName('initial')).toBe('初调')
      expect(store.getDebugTypeName('fine')).toBe('精调')
    })

    it('should get debug result name and type', () => {
      const store = useDictStore()
      expect(store.getDebugResultName('pass')).toBe('合格')
      expect(store.getDebugResultType('pass')).toBe('success')
      expect(store.getDebugResultName('fail')).toBe('不合格')
      expect(store.getDebugResultType('fail')).toBe('danger')
    })

    it('should get part type name', () => {
      const store = useDictStore()
      expect(store.getPartTypeName('purchased')).toBe('采购件')
      expect(store.getPartTypeName('self_made')).toBe('自制件')
    })
  })
})
