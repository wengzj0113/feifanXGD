import { reactive, ref, computed } from 'vue'

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

/** Allowed page-size values */
export const PAGE_SIZE_OPTIONS = Object.freeze([10, 20, 50, 100])

/** Hard upper bound for total (prevents overflow on misbehaving APIs) */
export const MAX_TOTAL = 1_000_000

// ---------------------------------------------------------------------------
// Validation helpers
// ---------------------------------------------------------------------------

/**
 * Clamp a number between min and max.
 * @param {number} value
 * @param {number} min
 * @param {number} max
 * @returns {number}
 */
function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value))
}

/**
 * Coerce a value to a positive integer, or return a default.
 * @param {unknown} value
 * @param {number} fallback
 * @returns {number}
 */
function toPositiveInt(value, fallback) {
  const n = parseInt(/** @type {string|number} */ (value), 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

// ---------------------------------------------------------------------------
// usePagination
// ---------------------------------------------------------------------------

/**
 * @typedef {Object} UsePaginationReturn
 * @property {import('vue').ReactiveObject<{ page: number, pageSize: number, total: number }>} pagination
 * @property {import('vue').Ref<boolean>}  loading
 * @property {() => void}                    reset
 * @property {(total: number) => void}      setTotal
 * @property {(size: number) => void}        setPageSize
 * @property {(page: number) => void}        setPage
 * @property {(delta: number) => void}       adjustPage
 * @property {(page: number) => void}        jumpToPage
 * @property {() => void}                   nextPage
 * @property {() => void}                   prevPage
 * @property {import('vue').ComputedRef<{ hasNextPage: boolean, hasPrevPage: boolean, totalPages: number, from: number, to: number, isFirstPage: boolean, isLastPage: boolean }>} pageInfo
 */

/**
 * Composable for managing paginated list state.
 *
 * @param {number} [defaultPageSize=20]
 * @returns {UsePaginationReturn}
 *
 * @example
 * const { pagination, loading, reset, setTotal, setPage, wrap } = usePagination()
 *
 * // Reset on new search
 * reset()
 *
 * // After API response
 * setTotal(res.total)
 *
 * // Compute slice
 * const start = (pagination.page - 1) * pagination.pageSize
 * const end = start + pagination.pageSize
 */
export function usePagination(defaultPageSize = 20) {
  const safePageSize = toPositiveInt(defaultPageSize, 20)

  /** @type {import('vue').ReactiveObject<{ page: number, pageSize: number, total: number }>} */
  const pagination = reactive({
    page: 1,
    pageSize: safePageSize,
    total: 0,
  })

  /** @type {import('vue').Ref<boolean>} */
  const loading = ref(false)

  // ---- Navigation helpers -----------------------------------------------

  /** Reset to page 1 (call on new search / filter). */
  const reset = () => {
    pagination.page = 1
  }

  /** Set total, clamped to MAX_TOTAL to prevent overflow. */
  const setTotal = (total) => {
    const n = toPositiveInt(total, 0)
    pagination.total = Math.min(n, MAX_TOTAL)
  }

  /** Update page size and return to page 1. */
  const setPageSize = (size) => {
    pagination.pageSize = toPositiveInt(size, 20)
    pagination.page = 1
  }

  /** Move to a specific page, clamped to valid range. */
  const setPage = (page) => {
    pagination.page = clamp(toPositiveInt(page, 1), 1, pageInfo.value.totalPages || 1)
  }

  /** Jump forward or backward by delta pages. */
  const adjustPage = (delta) => {
    setPage(pagination.page + delta)
  }

  /** Convenience alias for `setPage(page)`. */
  const jumpToPage = setPage

  const nextPage = () => adjustPage(1)
  const prevPage = () => adjustPage(-1)

  // ---- Computed helpers --------------------------------------------------

  /** Derived pagination metadata. */
  const pageInfo = computed(() => {
    const { page, pageSize, total } = pagination
    const totalPages = Math.ceil(total / pageSize) || 0
    const clampedPage = clamp(page, 1, totalPages || 1)
    const from = total === 0 ? 0 : (clampedPage - 1) * pageSize + 1
    const to = Math.min(clampedPage * pageSize, total)

    return {
      hasNextPage: clampedPage < totalPages,
      hasPrevPage: clampedPage > 1,
      totalPages,
      from,
      to,
      isFirstPage: clampedPage === 1,
      isLastPage: clampedPage === totalPages || totalPages === 0,
    }
  })

  return {
    pagination,
    loading,
    reset,
    setTotal,
    setPageSize,
    setPage,
    adjustPage,
    jumpToPage,
    nextPage,
    prevPage,
    pageInfo,
    // Named export of options for UI components
    PAGE_SIZE_OPTIONS,
  }
}

export default usePagination
