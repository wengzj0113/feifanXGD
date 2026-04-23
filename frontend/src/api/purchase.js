import request from './request'

/**
 * 采购管理 API
 */
export const purchaseApi = {
  // ============ 供应商管理 ============

  /**
   * 供应商列表
   */
  supplierList(params) {
    return request.get('/purchase/supplier/list', { params })
  },

  /**
   * 创建供应商
   */
  createSupplier(data) {
    return request.post('/purchase/supplier/create', data)
  },

  /**
   * 更新供应商
   */
  updateSupplier(data) {
    return request.post('/purchase/supplier/update', data)
  },

  // ============ 采购订单管理 ============

  /**
   * 采购订单列表
   */
  orderList(params) {
    return request.get('/purchase/order/list', { params })
  },

  /**
   * 采购订单详情
   */
  orderDetail(poId) {
    return request.get(`/purchase/order/detail/${poId}`)
  },

  /**
   * 创建采购订单
   */
  createOrder(data) {
    return request.post('/purchase/order/create', data)
  },

  /**
   * 更新采购订单
   */
  updateOrder(data) {
    return request.post('/purchase/order/update', data)
  },

  /**
   * 确认采购订单
   */
  confirmOrder(poId) {
    return request.post(`/purchase/order/confirm/${poId}`)
  },

  /**
   * 确认到货
   */
  receiveOrder(poId) {
    return request.post(`/purchase/order/receive/${poId}`)
  },

  /**
   * 取消采购订单
   */
  cancelOrder(poId) {
    return request.post(`/purchase/order/cancel/${poId}`)
  }
}

export default purchaseApi
