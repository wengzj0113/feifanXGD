<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">打印模板管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新建模板
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="模板编码">
          <el-input v-model="searchForm.templateCode" placeholder="请输入模板编码" clearable />
        </el-form-item>
        <el-form-item label="模板类型">
          <el-select v-model="searchForm.templateType" placeholder="请选择" clearable style="width: 150px">
            <el-option v-for="item in TEMPLATE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option :value="1" label="启用" />
            <el-option :value="0" label="禁用" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表区域 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="template_code" label="模板编码" width="150" />
        <el-table-column prop="template_name" label="模板名称" min-width="150" />
        <el-table-column prop="template_type_name" label="模板类型" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.template_type_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="page_width" label="尺寸(mm)" width="100">
          <template #default="{ row }">
            {{ row.page_width }}×{{ row.page_height }}
          </template>
        </el-table-column>
        <el-table-column prop="is_default" label="默认" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_default === 1" type="success" size="small">是</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_user_name" label="创建人" width="100" />
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="primary" link @click="handlePreview(row)">预览</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="700px"
      @close="handleDialogClose"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模板名称" prop="templateName">
              <el-input v-model="formData.templateName" placeholder="请输入模板名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模板类型" prop="templateType">
              <el-select v-model="formData.templateType" placeholder="请选择" style="width: 100%">
                <el-option v-for="item in TEMPLATE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="页面宽度">
              <el-input-number v-model="formData.pageWidth" :min="50" :max="300" style="width: 100%" /> mm
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="页面高度">
              <el-input-number v-model="formData.pageHeight" :min="20" :max="200" style="width: 100%" /> mm
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="设为默认">
          <el-switch v-model="formData.isDefault" :active-value="1" :inactive-value="0" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 预览对话框 -->
    <el-dialog v-model="previewVisible" title="标签预览" width="500px">
      <div class="preview-container">
        <div class="preview-label" :style="previewStyle">
          <div v-if="previewData.content">
            <div v-for="(item, key) in previewData.content" :key="key" :style="item.style">
              {{ item.text || getPreviewText(key) }}
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="previewVisible = false">关闭</el-button>
        <el-button type="primary" @click="handlePrint">打印</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { printTemplateApi } from '@/api/printTemplate'

const TEMPLATE_TYPES = [
  { value: 'work_order', label: '工单标签' },
  { value: 'part', label: '部件标签' },
  { value: 'equipment', label: '设备标签' },
  { value: 'serial', label: '序列号标签' }
]

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  templateCode: '',
  templateName: '',
  templateType: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const dialogTitle = ref('新建模板')
const editingId = ref(null)
const formRef = ref(null)
const formData = reactive({
  templateName: '',
  templateType: 'work_order',
  pageWidth: 100,
  pageHeight: 50,
  isDefault: 0,
  remark: ''
})
const formRules = {
  templateName: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  templateType: [{ required: true, message: '请选择模板类型', trigger: 'change' }]
}

const previewVisible = ref(false)
const previewData = ref({})
const previewStyle = computed(() => ({
  width: `${(previewData.value.page_width || 100) * 2}px`,
  height: `${(previewData.value.page_height || 50) * 2}px`
}))

const getPreviewText = (key) => {
  const samples = {
    code: 'WO202604010001',
    name: '设备名称',
    date: '2026-04-14'
  }
  return samples[key] || key
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await printTemplateApi.list({
      template_code: searchForm.templateCode || undefined,
      template_type: searchForm.templateType || undefined,
      status: searchForm.status,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list
    pagination.total = res.pagination.total
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.templateCode = ''
  searchForm.templateName = ''
  searchForm.templateType = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  dialogTitle.value = '新建模板'
  editingId.value = null
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = '编辑模板'
  editingId.value = row.id
  formData.templateName = row.template_name
  formData.templateType = row.template_type
  formData.pageWidth = row.page_width
  formData.pageHeight = row.page_height
  formData.isDefault = row.is_default
  formData.remark = row.remark || ''
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (editingId.value) {
          await printTemplateApi.update(editingId.value, formData)
          ElMessage.success('模板已更新')
        } else {
          await printTemplateApi.create(formData)
          ElMessage.success('模板已创建')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('Submit failed:', error)
      }
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该模板吗？', '删除模板', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await printTemplateApi.delete(row.id)
    ElMessage.success('模板已删除')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

const handlePreview = async (row) => {
  try {
    const res = await printTemplateApi.preview({
      template_id: row.id,
      template_type: row.template_type,
      data: { code: 'WO202604010001', name: '示例设备' }
    })
    previewData.value = res
    previewVisible.value = true
  } catch (error) {
    console.error('Preview failed:', error)
  }
}

const handlePrint = () => {
  ElMessage.success('已发送打印任务')
  previewVisible.value = false
}

const handleDialogClose = () => {
  formRef.value?.resetFields()
  formData.templateName = ''
  formData.templateType = 'work_order'
  formData.pageWidth = 100
  formData.pageHeight = 50
  formData.isDefault = 0
  formData.remark = ''
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.preview-container {
  display: flex;
  justify-content: center;
  padding: 20px;
  background: #f5f5f5;
}

.preview-label {
  background: white;
  border: 1px dashed #ccc;
  padding: 10px;
  font-size: 12px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
