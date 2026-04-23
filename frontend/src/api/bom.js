import request from './request'

export const bomApi = {
  // 创建BOM
  create(data) {
    return request.post('/bom/create', data)
  },

  // 查询BOM列表
  list(params) {
    return request.get('/bom/list', { params })
  },

  // 获取BOM详情
  detail(id) {
    return request.get(`/bom/detail/${id}`)
  },

  // 更新BOM
  update(id, data) {
    return request.put(`/bom/update/${id}`, data)
  },

  // 删除BOM
  delete(id) {
    return request.delete(`/bom/delete/${id}`)
  },

  // 获取BOM物料列表
  getItems(bomId) {
    return request.get(`/bom/item/list/${bomId}`)
  },

  // 添加BOM物料
  addItem(bomId, data) {
    return request.post(`/bom/item/add?bom_id=${bomId}`, data)
  },

  // 更新BOM物料
  updateItem(itemId, data) {
    return request.put(`/bom/item/update/${itemId}`, data)
  },

  // 删除BOM物料
  deleteItem(itemId) {
    return request.delete(`/bom/item/delete/${itemId}`)
  },

  // 根据产品型号查询BOM
  queryByProductModel(productModel) {
    return request.get(`/bom/query/${productModel}`)
  },

  // 复制BOM
  copy(data) {
    return request.post('/bom/copy', data)
  },

  // 工单BOM追溯
  trace(woId) {
    return request.get(`/bom/trace/${woId}`)
  },

  // 导入预览（步骤1）
  importPreview(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/bom/import-preview', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // 执行导入（步骤2）
  importBom(file, bomMapping, itemMapping) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('bom_mapping', JSON.stringify(bomMapping))
    formData.append('item_mapping', JSON.stringify(itemMapping))
    return request.post('/bom/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export default bomApi
