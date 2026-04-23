/**
 * 分页 Hook 测试
 */

import { describe, it, expect } from 'vitest'
import { usePagination } from '@/composables/usePagination.js'

describe('usePagination', () => {
  it('should initialize with default values', () => {
    const { pagination } = usePagination()
    expect(pagination.page).toBe(1)
    expect(pagination.pageSize).toBe(20)
    expect(pagination.total).toBe(0)
  })

  it('should accept custom default page size', () => {
    const { pagination } = usePagination(50)
    expect(pagination.pageSize).toBe(50)
  })

  describe('setTotal', () => {
    it('should set total value', () => {
      const { pagination, setTotal } = usePagination()
      setTotal(100)
      expect(pagination.total).toBe(100)
    })

    it('should handle zero total', () => {
      const { pagination, setTotal } = usePagination()
      setTotal(0)
      expect(pagination.total).toBe(0)
    })

    it('should handle negative input', () => {
      const { pagination, setTotal } = usePagination()
      setTotal(-10)
      expect(pagination.total).toBe(0)
    })
  })

  describe('setPageSize', () => {
    it('should set page size and reset page to 1', () => {
      const { pagination, setPageSize } = usePagination()
      setPageSize(50)
      expect(pagination.pageSize).toBe(50)
      expect(pagination.page).toBe(1)
    })
  })

  describe('setPage', () => {
    it('should set current page when total > 0', () => {
      const { pagination, setPage, setTotal } = usePagination()
      setTotal(100) // Set total first to enable page navigation
      setPage(5)
      expect(pagination.page).toBe(5)
    })

    it('should clamp to valid range when total is 0', () => {
      const { pagination, setPage } = usePagination()
      // When total is 0, page is clamped to 1
      setPage(5)
      expect(pagination.page).toBe(1)
    })

    it('should handle negative page by clamping to 1', () => {
      const { pagination, setPage, setTotal } = usePagination()
      setTotal(100)
      setPage(-5)
      expect(pagination.page).toBe(1)
    })
  })

  describe('reset', () => {
    it('should reset page to 1', () => {
      const { pagination, reset, setPage, setTotal } = usePagination()
      setTotal(100)
      setPage(10)
      reset()
      expect(pagination.page).toBe(1)
    })
  })

  describe('nextPage and prevPage', () => {
    it('should navigate to next page when total > 0', () => {
      const { pagination, nextPage, setTotal } = usePagination()
      setTotal(100)
      nextPage()
      expect(pagination.page).toBe(2)
    })

    it('should navigate to previous page', () => {
      const { pagination, setPage, prevPage, setTotal } = usePagination()
      setTotal(100)
      setPage(3)
      prevPage()
      expect(pagination.page).toBe(2)
    })

    it('should not go below page 1', () => {
      const { pagination, prevPage } = usePagination()
      prevPage()
      expect(pagination.page).toBe(1)
    })
  })

  describe('PAGE_SIZE_OPTIONS', () => {
    it('should export page size options', () => {
      const { PAGE_SIZE_OPTIONS } = usePagination()
      expect(Array.isArray(PAGE_SIZE_OPTIONS)).toBe(true)
      expect(PAGE_SIZE_OPTIONS).toContain(10)
      expect(PAGE_SIZE_OPTIONS).toContain(20)
      expect(PAGE_SIZE_OPTIONS).toContain(50)
      expect(PAGE_SIZE_OPTIONS).toContain(100)
    })
  })
})
