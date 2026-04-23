<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">字典管理</h2>
    </div>

    <el-row :gutter="16">
      <!-- 左侧：字典类型 -->
      <el-col :span="6">
        <el-card class="type-card" :body-style="{ padding: '0' }">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><Collection /></el-icon>
                字典类型
              </span>
              <el-button type="primary" link @click="handleAddType">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>

          <!-- 搜索 -->
          <div class="type-search">
            <el-input
              v-model="typeSearchKeyword"
              placeholder="搜索类型名称/代码"
              clearable
              :prefix-icon="Search"
              @input="filterTypes"
            />
          </div>

          <!-- 类型列表 -->
          <div class="type-list" v-loading="typeLoading">
            <div
              v-for="item in filteredTypes"
              :key="item.id"
              class="type-item"
              :class="{ active: currentType?.id === item.id }"
              @click="handleTypeClick(item)"
            >
              <div class="type-item-main">
                <div class="type-item-name">{{ item.dict_name }}</div>
                <div class="type-item-code">{{ item.dict_type }}</div>
              </div>
              <div class="type-item-actions" @click.stop>
                <el-button type="primary" link size="small" @click="handleEditType(item)">
                  <el-icon><Edit /></el-icon>
                </el-button>
                <el-button type="danger" link size="small" @click="handleDeleteType(item)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </div>
            <el-empty v-if="!filteredTypes.length" description="暂无字典类型" :image-size="60" />
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：字典项 -->
      <el-col :span="18">
        <el-card>
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><FolderOpened /></el-icon>
                字典项 - {{ currentType?.dict_name || '请选择类型' }}
              </span>
              <el-button
                type="primary"
                :disabled="!currentType"
                @click="handleAddDict"
              >
                <el-icon><Plus /></el-icon>
                新增字典项
              </el-button>
            </div>
          </template>

          <!-- 搜索 -->
          <el-form :inline="true" :model="dictSearchForm" class="dict-search-form">
            <el-form-item>
              <el-input
                v-model="dictSearchForm.keyword"
                placeholder="搜索标签/值"
                clearable
                :prefix-icon="Search"
                style="width: 220px"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleDictSearch">查询</el-button>
              <el-button @click="handleDictReset">重置</el-button>
            </el-form-item>
          </el-form>

          <!-- 字典项表格 -->
          <el-table :data="dictList" v-loading="dictLoading" style="width: 100%">
            <el-table-column type="index" label="序号" width="60" align="center" />
            <el-table-column prop="dict_label" label="字典标签" width="150" />
            <el-table-column prop="dict_value" label="字典值" width="150" />
            <el-table-column prop="dict_sort" label="排序" width="80" align="center" />
            <el-table-column prop="status" label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
                  {{ row.status === 1 ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="create_time" label="创建时间" width="170">
              <template #default="{ row }">{{ formatDate(row.create_time) }}</template>
            </el-table-column>
            <el-table-column label="操作" fixed="right" width="180">
              <template #default="{ row }">
                <el-switch
                  v-model="row.status"
                  :active-value="1"
                  :inactive-value="0"
                  inline-prompt
                  active-text="启"
                  inactive-text="禁"
                  style="margin-right: 8px"
                  @change="(val) => handleStatusChange(row, val)"
                />
                <el-button type="primary" link @click="handleEditDict(row)">
                  <el-icon><Edit /></el-icon>
                </el-button>
                <el-button type="danger" link @click="handleDeleteDict(row)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 分页 -->
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
            style="margin-top: 16px; justify-content: flex-end"
          />
        </el-card>
      </el-col>
    </el-row>

    <!-- 字典类型对话框 -->
    <el-dialog v-model="typeDialogVisible" :title="typeDialogTitle" width="450px" destroy-on-close>
      <el-form ref="typeFormRef" :model="typeForm" :rules="typeRules" label-width="90px">
        <el-form-item label="类型代码" prop="dict_type">
          <el-input v-model="typeForm.dict_type" :disabled="!!typeForm.id" placeholder="如：work_order_status" />
        </el-form-item>
        <el-form-item label="类型名称" prop="dict_name">
          <el-input v-model="typeForm.dict_name" placeholder="如：工单状态" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="typeForm.remark" type="textarea" :rows="3" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="typeDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="typeSubmitLoading" @click="handleSubmitType">确定</el-button>
      </template>
    </el-dialog>

    <!-- 字典项对话框 -->
    <el-dialog v-model="dictDialogVisible" :title="dictDialogTitle" width="450px" destroy-on-close>
      <el-form ref="dictFormRef" :model="dictForm" :rules="dictRules" label-width="90px">
        <el-form-item label="字典标签" prop="dict_label">
          <el-input v-model="dictForm.dict_label" placeholder="如：待设计" />
        </el-form-item>
        <el-form-item label="字典值" prop="dict_value">
          <el-input v-model="dictForm.dict_value" placeholder="如：0 或 pending" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="dictForm.dict_sort" :min="0" :max="999" style="width: 150px" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dictDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="dictSubmitLoading" @click="handleSubmitDict">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Search, Edit, Delete, Collection, FolderOpened
} from '@element-plus/icons-vue'
import { systemApi } from '@/api/system'
import { formatDateTime } from '@/utils'

// ===== 字典类型 =====
const typeLoading = ref(false)
const dictTypes = ref([])
const filteredTypes = ref([])
const typeSearchKeyword = ref('')
const currentType = ref(null)

const fetchDictTypes = async () => {
  typeLoading.value = true
  try {
    const res = await systemApi.dictTypeList({ keyword: typeSearchKeyword.value || undefined })
    dictTypes.value = res.list || []
    filterTypes()
    // 如果之前有选中的类型，尝试保持选中
    if (currentType.value) {
      const found = dictTypes.value.find(t => t.id === currentType.value.id)
      if (found) {
        currentType.value = found
      } else if (dictTypes.value.length) {
        currentType.value = dictTypes.value[0]
      } else {
        currentType.value = null
      }
    } else if (dictTypes.value.length) {
      currentType.value = dictTypes.value[0]
    }
    if (currentType.value) {
      fetchDictList()
    }
  } catch (error) {
    ElMessage.error(error.message || '获取字典类型失败')
  } finally {
    typeLoading.value = false
  }
}

const filterTypes = () => {
  const kw = typeSearchKeyword.value.trim().toLowerCase()
  if (!kw) {
    filteredTypes.value = dictTypes.value
    return
  }
  filteredTypes.value = dictTypes.value.filter(t =>
    (t.dict_name && t.dict_name.toLowerCase().includes(kw)) ||
    (t.dict_type && t.dict_type.toLowerCase().includes(kw))
  )
}

const handleTypeClick = (item) => {
  currentType.value = item
  pagination.page = 1
  fetchDictList()
}

// ===== 字典项 =====
const dictLoading = ref(false)
const dictList = ref([])
const dictSearchForm = reactive({ keyword: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

const fetchDictList = async () => {
  if (!currentType.value) {
    dictList.value = []
    pagination.total = 0
    return
  }
  dictLoading.value = true
  try {
    const res = await systemApi.dictList({
      dict_type_id: currentType.value.id,
      keyword: dictSearchForm.keyword || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    dictList.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    ElMessage.error(error.message || '获取字典项失败')
    dictList.value = []
  } finally {
    dictLoading.value = false
  }
}

const handleDictSearch = () => {
  pagination.page = 1
  fetchDictList()
}

const handleDictReset = () => {
  dictSearchForm.keyword = ''
  handleDictSearch()
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  pagination.page = 1
  fetchDictList()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchDictList()
}

// ===== 字典类型 CRUD =====
const typeDialogVisible = ref(false)
const typeDialogTitle = ref('新增字典类型')
const typeSubmitLoading = ref(false)
const typeFormRef = ref()
const typeForm = reactive({ id: null, dict_type: '', dict_name: '', remark: '' })

const typeRules = {
  dict_type: [
    { required: true, message: '请输入类型代码', trigger: 'blur' },
    { pattern: /^[a-zA-Z][a-zA-Z0-9_]*$/, message: '类型代码必须以字母开头，只能包含字母、数字和下划线', trigger: 'blur' }
  ],
  dict_name: [{ required: true, message: '请输入类型名称', trigger: 'blur' }]
}

const handleAddType = () => {
  typeForm.id = null
  typeForm.dict_type = ''
  typeForm.dict_name = ''
  typeForm.remark = ''
  typeDialogTitle.value = '新增字典类型'
  typeDialogVisible.value = true
}

const handleEditType = (row) => {
  typeForm.id = row.id
  typeForm.dict_type = row.dict_type
  typeForm.dict_name = row.dict_name
  typeForm.remark = row.remark || ''
  typeDialogTitle.value = '编辑字典类型'
  typeDialogVisible.value = true
}

const handleSubmitType = async () => {
  const valid = await typeFormRef.value?.validate().catch(() => false)
  if (!valid) return

  typeSubmitLoading.value = true
  try {
    if (typeForm.id) {
      await systemApi.dictTypeUpdate({
        id: typeForm.id,
        dict_name: typeForm.dict_name,
        remark: typeForm.remark
      })
      ElMessage.success('更新成功')
    } else {
      await systemApi.dictTypeCreate({
        dict_type: typeForm.dict_type,
        dict_name: typeForm.dict_name,
        remark: typeForm.remark
      })
      ElMessage.success('创建成功')
    }
    typeDialogVisible.value = false
    fetchDictTypes()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    typeSubmitLoading.value = false
  }
}

const handleDeleteType = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除字典类型"${row.dict_name}"吗？`, '提示', { type: 'warning' })
    await systemApi.dictTypeDelete(row.id)
    ElMessage.success('删除成功')
    if (currentType.value?.id === row.id) {
      currentType.value = null
    }
    fetchDictTypes()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}

// ===== 字典项 CRUD =====
const dictDialogVisible = ref(false)
const dictDialogTitle = ref('新增字典项')
const dictSubmitLoading = ref(false)
const dictFormRef = ref()
const dictForm = reactive({ id: null, dict_label: '', dict_value: '', dict_sort: 1 })

const dictRules = {
  dict_label: [{ required: true, message: '请输入字典标签', trigger: 'blur' }],
  dict_value: [{ required: true, message: '请输入字典值', trigger: 'blur' }]
}

const handleAddDict = () => {
  dictForm.id = null
  dictForm.dict_label = ''
  dictForm.dict_value = ''
  dictForm.dict_sort = 1
  dictDialogTitle.value = '新增字典项'
  dictDialogVisible.value = true
}

const handleEditDict = (row) => {
  dictForm.id = row.id
  dictForm.dict_label = row.dict_label
  dictForm.dict_value = row.dict_value
  dictForm.dict_sort = row.dict_sort ?? 1
  dictDialogTitle.value = '编辑字典项'
  dictDialogVisible.value = true
}

const handleSubmitDict = async () => {
  const valid = await dictFormRef.value?.validate().catch(() => false)
  if (!valid) return

  dictSubmitLoading.value = true
  try {
    if (dictForm.id) {
      await systemApi.dictUpdate({
        id: dictForm.id,
        dict_label: dictForm.dict_label,
        dict_value: dictForm.dict_value,
        dict_sort: dictForm.dict_sort
      })
      ElMessage.success('更新成功')
    } else {
      await systemApi.dictCreate({
        dict_type_id: currentType.value.id,
        dict_label: dictForm.dict_label,
        dict_value: dictForm.dict_value,
        dict_sort: dictForm.dict_sort
      })
      ElMessage.success('创建成功')
    }
    dictDialogVisible.value = false
    fetchDictList()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    dictSubmitLoading.value = false
  }
}

const handleDeleteDict = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除字典项"${row.dict_label}"吗？`, '提示', { type: 'warning' })
    await systemApi.dictDelete(row.id)
    ElMessage.success('删除成功')
    fetchDictList()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}

const handleStatusChange = async (row, val) => {
  try {
    await systemApi.dictUpdate({ id: row.id, status: val })
    ElMessage.success(val === 1 ? '已启用' : '已禁用')
  } catch (error) {
    ElMessage.error(error.message || '状态更新失败')
    // 回滚状态
    row.status = val === 1 ? 0 : 1
  }
}

const formatDate = (v) => {
  if (!v) return '-'
  try { return formatDateTime(v) } catch { return v }
}

onMounted(() => {
  fetchDictTypes()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
}

.type-card {
  height: calc(100vh - 180px);
  display: flex;
  flex-direction: column;
}

.type-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.type-search {
  padding: 12px 16px;
  border-bottom: 1px solid #ebeef5;
}

.type-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.type-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  margin-bottom: 4px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.type-item:hover {
  background-color: #f5f7fa;
}

.type-item.active {
  background-color: #ecf5ff;
  border-left: 3px solid #409eff;
}

.type-item-main {
  flex: 1;
  min-width: 0;
}

.type-item-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.type-item-code {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.type-item-actions {
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.2s;
}

.type-item:hover .type-item-actions {
  opacity: 1;
}

.dict-search-form {
  margin-bottom: 16px;
}

:deep(.el-card__header) {
  padding: 12px 16px;
}
</style>
