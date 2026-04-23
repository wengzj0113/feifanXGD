<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">调试参数模板</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新建模板
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备类型">
          <el-input v-model="searchForm.deviceType" placeholder="输入设备类型" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 模板列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="template_name" label="模板名称" min-width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.template_name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="device_type" label="设备类型" width="150" />
        <el-table-column prop="parameters" label="参数数量" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="info" size="small">{{ row.parameters?.length || 0 }} 个</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
        <el-table-column prop="create_time" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模板' : '新建模板'"
      width="700px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="模板名称" prop="template_name">
          <el-input v-model="form.template_name" placeholder="输入模板名称" />
        </el-form-item>
        <el-form-item label="设备类型" prop="device_type">
          <el-input v-model="form.device_type" placeholder="输入设备类型，如：分容柜、老化房" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="输入备注" />
        </el-form-item>

        <el-divider content-position="left">调试参数</el-divider>

        <div class="params-section">
          <div class="params-header">
            <el-button type="primary" size="small" @click="handleAddParam">
              <el-icon><Plus /></el-icon>
              添加参数
            </el-button>
          </div>

          <el-table :data="form.parameters" border size="small">
            <el-table-column label="参数名称" width="180">
              <template #default="{ row, $index }">
                <el-input v-model="row.name" placeholder="如：电压" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="参数值" width="150">
              <template #default="{ row, $index }">
                <el-input v-model="row.value" placeholder="默认值" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="单位" width="100">
              <template #default="{ row, $index }">
                <el-input v-model="row.unit" placeholder="如：V" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="最小值" width="100">
              <template #default="{ row, $index }">
                <el-input-number v-model="row.min" :min="0" size="small" style="width: 90px" />
              </template>
            </el-table-column>
            <el-table-column label="最大值" width="100">
              <template #default="{ row, $index }">
                <el-input-number v-model="row.max" :min="0" size="small" style="width: 90px" />
              </template>
            </el-table-column>
            <el-table-column label="备注" min-width="120">
              <template #default="{ row, $index }">
                <el-input v-model="row.remark" placeholder="参数说明" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70" align="center">
              <template #default="{ $index }">
                <el-button type="danger" link size="small" @click="handleRemoveParam($index)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="模板详情" width="700px">
      <el-descriptions v-if="currentTemplate" :column="2" border>
        <el-descriptions-item label="模板名称" :span="2">
          <strong>{{ currentTemplate.template_name }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="设备类型">
          {{ currentTemplate.device_type }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(currentTemplate.create_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentTemplate.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <el-divider v-if="currentTemplate?.parameters?.length" content-position="left">
        调试参数 ({{ currentTemplate.parameters?.length }})
      </el-divider>

      <el-table
        v-if="currentTemplate?.parameters?.length"
        :data="currentTemplate.parameters"
        border
        size="small"
      >
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="name" label="参数名称" width="120" />
        <el-table-column prop="value" label="默认值" width="100" />
        <el-table-column prop="unit" label="单位" width="80" align="center" />
        <el-table-column label="范围" width="150">
          <template #default="{ row }">
            {{ row.min ?? '-' }} ~ {{ row.max ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" show-overflow-tooltip />
      </el-table>

      <el-empty v-else description="暂无参数定义" :image-size="60" />

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleEdit(currentTemplate); detailVisible = false">
          编辑模板
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { debugApi } from '@/api/debug'
import { formatDateTime } from '@/utils'

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  deviceType: ''
})

const dialogVisible = ref(false)
const detailVisible = ref(false)
const submitting = ref(false)
const isEdit = ref(false)
const currentTemplate = ref(null)
const formRef = ref(null)

const form = reactive({
  id: null,
  template_name: '',
  device_type: '',
  remark: '',
  parameters: []
})

const rules = {
  template_name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' }
  ],
  device_type: [
    { required: true, message: '请输入设备类型', trigger: 'blur' }
  ]
}

// 获取模板列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await debugApi.templateList({
      device_type: searchForm.deviceType || undefined
    })
    tableData.value = res.list || []
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  fetchData()
}

// 重置
const handleReset = () => {
  searchForm.deviceType = ''
  handleSearch()
}

// 新增
const handleCreate = () => {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    template_name: '',
    device_type: '',
    remark: '',
    parameters: []
  })
  dialogVisible.value = true
}

// 编辑
const handleEdit = async (row) => {
  isEdit.value = true
  try {
    const detail = await debugApi.templateDetail(row.id)
    Object.assign(form, {
      id: detail.id,
      template_name: detail.template_name,
      device_type: detail.device_type,
      remark: detail.remark || '',
      parameters: detail.parameters || []
    })
    dialogVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

// 查看详情
const handleView = async (row) => {
  try {
    currentTemplate.value = await debugApi.templateDetail(row.id)
    detailVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

// 添加参数
const handleAddParam = () => {
  form.parameters.push({
    name: '',
    value: '',
    unit: '',
    min: null,
    max: null,
    remark: ''
  })
}

// 删除参数
const handleRemoveParam = (index) => {
  form.parameters.splice(index, 1)
}

// 提交表单
const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  // 验证参数
  const invalidParam = form.parameters.find(p => !p.name)
  if (invalidParam) {
    ElMessage.warning('请完善参数名称')
    return
  }

  submitting.value = true
  try {
    const data = {
      template_name: form.template_name,
      device_type: form.device_type,
      remark: form.remark,
      parameters: form.parameters.filter(p => p.name)
    }

    if (isEdit.value) {
      data.id = form.id
      await debugApi.updateTemplate(data)
      ElMessage.success('模板更新成功')
    } else {
      await debugApi.createTemplate(data)
      ElMessage.success('模板创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Submit failed:', error)
    ElMessage.error(error.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除模板"${row.template_name}"吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await debugApi.deleteTemplate(row.id)
      ElMessage.success('模板已删除')
      fetchData()
    } catch (error) {
      console.error('Delete failed:', error)
      ElMessage.error(error.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.params-section {
  margin-top: 10px;
}

.params-header {
  margin-bottom: 10px;
}
</style>
