<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">批量打印</h2>
    </div>

    <!-- 选择打印项 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="打印类型">
          <el-select v-model="searchForm.templateType" placeholder="请选择" style="width: 150px">
            <el-option v-for="item in TEMPLATE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="模板">
          <el-select v-model="searchForm.templateId" placeholder="请选择" clearable style="width: 200px">
            <el-option v-for="item in templates" :key="item.id" :label="item.template_name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 已选打印项 -->
    <el-card class="selected-card">
      <template #header>
        <div class="card-header">
          <span>已选打印项 ({{ selectedItems.length }}项)</span>
          <div>
            <el-input-number v-model="copies" :min="1" :max="100" style="margin-right: 10px" /> 份
            <el-button type="primary" :disabled="selectedItems.length === 0" @click="handleBatchPrint">
              批量打印
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="selectedItems" style="width: 100%" v-if="selectedItems.length > 0">
        <el-table-column prop="code" label="编号" width="200" />
        <el-table-column prop="name" label="名称" min-width="150" />
        <el-table-column prop="type" label="类型" width="120" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" link @click="handleRemove(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="请从下方列表选择要打印的项" />
    </el-card>

    <!-- 可选打印项列表 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>可选打印项</span>
          <el-button type="primary" size="small" @click="handleAddAll">添加全部</el-button>
        </div>
      </template>

      <el-table :data="availableItems" v-loading="loading" style="width: 100%">
        <el-table-column type="selection" width="55" />
        <el-table-column prop="wo_code" label="工单编号" width="160" v-if="searchForm.templateType === 'work_order'" />
        <el-table-column prop="device_type" label="设备类型" width="120" v-if="searchForm.templateType === 'work_order'" />
        <el-table-column prop="device_serial" label="设备序列号" width="180" v-if="searchForm.templateType === 'work_order'" />
        <el-table-column prop="part_code" label="部件编号" width="150" v-if="searchForm.templateType === 'part'" />
        <el-table-column prop="part_name" label="部件名称" min-width="150" v-if="searchForm.templateType === 'part'" />
        <el-table-column prop="equipment_code" label="设备编码" width="150" v-if="searchForm.templateType === 'equipment'" />
        <el-table-column prop="equipment_name" label="设备名称" min-width="150" v-if="searchForm.templateType === 'equipment'" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleAdd(row)">添加</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { workOrderApi } from '@/api/workOrder'
import { printTemplateApi } from '@/api/printTemplate'

const TEMPLATE_TYPES = [
  { value: 'work_order', label: '工单标签' },
  { value: 'part', label: '部件标签' },
  { value: 'equipment', label: '设备标签' },
  { value: 'serial', label: '序列号标签' }
]

const loading = ref(false)
const templates = ref([])
const availableItems = ref([])
const selectedItems = ref([])
const copies = ref(1)
const searchForm = reactive({
  templateType: 'work_order',
  templateId: null
})

const fetchTemplates = async () => {
  try {
    const res = await printTemplateApi.list({
      template_type: searchForm.templateType,
      status: 1,
      page_size: 100
    })
    templates.value = res.list || []
  } catch (error) {
    console.error('Fetch templates failed:', error)
  }
}

const fetchItems = async () => {
  loading.value = true
  try {
    if (searchForm.templateType === 'work_order') {
      const res = await workOrderApi.list({ page_size: 100 })
      availableItems.value = (res.list || []).map(item => ({
        id: item.id,
        code: item.wo_code,
        name: item.device_type,
        type: '工单'
      }))
    }
    // 可扩展其他类型...
  } catch (error) {
    console.error('Fetch items failed:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = async () => {
  await fetchTemplates()
  await fetchItems()
}

const handleAdd = (row) => {
  const exists = selectedItems.value.find(item => item.code === row.code)
  if (exists) {
    ElMessage.warning('该项已在打印列表中')
    return
  }
  selectedItems.value.push(row)
}

const handleAddAll = () => {
  availableItems.value.forEach(item => {
    const exists = selectedItems.value.find(s => s.code === item.code)
    if (!exists) {
      selectedItems.value.push(item)
    }
  })
}

const handleRemove = (row) => {
  const index = selectedItems.value.findIndex(item => item.code === row.code)
  if (index > -1) {
    selectedItems.value.splice(index, 1)
  }
}

const handleBatchPrint = async () => {
  if (selectedItems.value.length === 0) {
    ElMessage.warning('请选择要打印的项')
    return
  }

  try {
    const res = await printTemplateApi.batchPrint({
      template_id: searchForm.templateId || undefined,
      template_type: searchForm.templateType,
      items: selectedItems.value.map(item => ({ id: item.id, code: item.code })),
      copies: copies.value
    })
    ElMessage.success(`已提交 ${res.total_copies} 张标签到打印队列`)
    selectedItems.value = []
  } catch (error) {
    console.error('Batch print failed:', error)
  }
}

onMounted(() => {
  handleSearch()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.selected-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
