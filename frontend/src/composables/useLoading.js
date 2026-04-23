import { ref, computed } from 'vue'

/**
 * @typedef {Object} UseLoadingReturn
 * @property {import('vue').Ref<boolean>}   loading
 * @property {import('vue').Ref<string>}    loadingMessage
 * @property {() => void}                   start
 * @property {() => void}                   stop
 * @property {(msg?: string) => void}        setMessage
 * @property {<T>(fn: () => Promise<T>, msg?: string) => Promise<T>} wrap
 * @property {() => void}                   toggle
 */

/**
 * Composable for managing async-operation loading states.
 *
 * @param {boolean} [initialState=false]
 * @returns {UseLoadingReturn}
 *
 * @example
 * const { loading, start, stop, wrap } = useLoading()
 *
 * // Option 1: manual
 * start()
 * await doThing()
 * stop()
 *
 * // Option 2: wrapped
 * await wrap(doThing)
 *
 * // Option 3: with loading message
 * await wrap(doThing, '处理中...')
 */
export function useLoading(initialState = false) {
  /** @type {import('vue').Ref<boolean>} */
  const loading = ref(initialState)
  /** @type {import('vue').Ref<string>} */
  const loadingMessage = ref('')

  /**
   * Enter loading state.
   * @param {string} [message]
   */
  const start = (message) => {
    loading.value = true
    if (message !== undefined) {
      loadingMessage.value = message
    }
  }

  /** Exit loading state. */
  const stop = () => {
    loading.value = false
    loadingMessage.value = ''
  }

  /**
   * Update the loading message without changing the loading state.
   * @param {string} message
   */
  const setMessage = (message) => {
    loadingMessage.value = message
  }

  /**
   * Toggle loading state.
   */
  const toggle = () => {
    loading.value = !loading.value
    if (!loading.value) {
      loadingMessage.value = ''
    }
  }

  /**
   * Wrap an async function: enters loading state before execution,
   * exits on completion or error.
   *
   * @template T
   * @param {() => Promise<T>} fn
   * @param {string} [message]
   * @returns {Promise<T>}
   */
  const wrap = async (fn, message) => {
    if (typeof fn !== 'function') {
      throw new TypeError('useLoading.wrap: argument must be a function')
    }
    start(message)
    try {
      return await fn()
    } finally {
      stop()
    }
  }

  return {
    loading,
    loadingMessage,
    start,
    stop,
    setMessage,
    toggle,
    wrap,
  }
}

/**
 * Composable that wraps a boolean ref and exposes a toggle action.
 *
 * @param {import('vue').Ref<boolean>} boolRef
 * @returns {{ toggle: () => void }}
 */
export function useToggle(boolRef) {
  return {
    toggle: () => {
      boolRef.value = !boolRef.value
    },
  }
}

export default useLoading
