import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'

/**
 * 统一消息提示
 */
export function useNotify() {
  const success = (message, options = {}) => {
    ElMessage.success({ message, duration: 3000, ...options })
  }

  const error = (message, options = {}) => {
    ElMessage.error({ message, duration: 5000, ...options })
  }

  const warning = (message, options = {}) => {
    ElMessage.warning({ message, duration: 4000, ...options })
  }

  const info = (message, options = {}) => {
    ElMessage.info({ message, duration: 3000, ...options })
  }

  const confirm = (message, title = '确认') => {
    return ElMessageBox.confirm(message, title, {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
  }

  const prompt = (message, title = '输入') => {
    return ElMessageBox.prompt(message, title, {
      confirmButtonText: '确定',
      cancelButtonText: '取消'
    })
  }

  const notify = (options) => {
    ElNotification(options)
  }

  const notifySuccess = (title, message) => {
    ElNotification.success({ title, message })
  }

  const notifyError = (title, message) => {
    ElNotification.error({ title, message })
  }

  return {
    success,
    error,
    warning,
    info,
    confirm,
    prompt,
    notify,
    notifySuccess,
    notifyError
  }
}
