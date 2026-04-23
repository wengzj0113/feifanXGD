/**
 * 加载状态 Hook 测试
 */

import { describe, it, expect, vi } from 'vitest'
import { useLoading, useToggle } from '@/composables/useLoading.js'

describe('useLoading', () => {
  it('should initialize with false state', () => {
    const { loading } = useLoading()
    expect(loading.value).toBe(false)
  })

  it('should initialize with true state when specified', () => {
    const { loading } = useLoading(true)
    expect(loading.value).toBe(true)
  })

  describe('start and stop', () => {
    it('should set loading to true on start', () => {
      const { loading, start } = useLoading()
      start()
      expect(loading.value).toBe(true)
    })

    it('should set loading to false on stop', () => {
      const { loading, start, stop } = useLoading()
      start()
      stop()
      expect(loading.value).toBe(false)
    })
  })

  describe('toggle', () => {
    it('should toggle loading state', () => {
      const { loading, toggle } = useLoading()
      expect(loading.value).toBe(false)
      toggle()
      expect(loading.value).toBe(true)
      toggle()
      expect(loading.value).toBe(false)
    })
  })

  describe('setMessage', () => {
    it('should update loading message', () => {
      const { loadingMessage, setMessage } = useLoading()
      setMessage('Loading data...')
      expect(loadingMessage.value).toBe('Loading data...')
    })
  })

  describe('wrap', () => {
    it('should wrap async function and set loading', async () => {
      const { loading, wrap } = useLoading()
      const asyncFn = vi.fn().mockResolvedValue('result')

      const resultPromise = wrap(asyncFn)
      expect(loading.value).toBe(true)

      const result = await resultPromise
      expect(loading.value).toBe(false)
      expect(result).toBe('result')
    })

    it('should reset loading on error', async () => {
      const { loading, wrap } = useLoading()
      const error = new Error('Test error')
      const asyncFn = vi.fn().mockRejectedValue(error)

      await expect(wrap(asyncFn)).rejects.toThrow('Test error')
      expect(loading.value).toBe(false)
    })
  })
})

describe('useToggle', () => {
  it('should create toggle for boolean ref', () => {
    const boolRef = { value: false }
    const { toggle } = useToggle(boolRef)

    expect(boolRef.value).toBe(false)
    toggle()
    expect(boolRef.value).toBe(true)
  })
})
