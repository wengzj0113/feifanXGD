<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">设计图纸管理</h2>
      <el-button type="primary" @click="handleUpload">
        <el-icon><Upload /></el-icon>
        上传图纸
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="文件分类">
          <el-select v-model="searchForm.category" placeholder="请选择" clearable>
            <el-option label="设计图" value="design" />
            <el-option label="原理图" value="schematic" />
            <el-option label="装配图" value="assembly" />
            <el-option label="零件图" value="parts" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 文件列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="file_name" label="文件名" min-width="200">
          <template #default="{ row }">
            <div class="file-info">
              <el-icon class="file-icon" :class="'icon-' + row.file_type">
                <Document />
              </el-icon>
              <el-link type="primary" @click="handlePreview(row)">
                {{ row.file_name }}
              </el-link>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ getCategoryName(row.category) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="file_type" label="类型" width="80">
          <template #default="{ row }">
            <span class="file-type">{{ row.file_type.toUpperCase() }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="file_size_formatted" label="大小" width="100" align="right" />
        <el-table-column prop="version" label="版本" width="80" align="center" />
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="create_time" label="上传时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handlePreview(row)">预览</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 上传对话框 -->
    <el-dialog v-model="uploadDialogVisible" title="上传图纸" width="500px">
      <el-form ref="uploadFormRef" :model="uploadForm" :rules="uploadRules" label-width="100px">
        <el-form-item label="选择文件" prop="file">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            accept=".pdf,.jpg,.jpeg,.png,.dwg,.dxf"
            drag
          >
            <el-icon class="el-icon--upload"><Upload /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处，或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 PDF、DWG、DXF、JPG、PNG 格式，单个文件不超过 50MB
              </div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="文件分类" prop="category">
          <el-select v-model="uploadForm.category" placeholder="请选择" style="width: 100%">
            <el-option label="设计图" value="design" />
            <el-option label="原理图" value="schematic" />
            <el-option label="装配图" value="assembly" />
            <el-option label="零件图" value="parts" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本号">
          <el-input v-model="uploadForm.version" placeholder="如：V1.0" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="uploadForm.description" type="textarea" :rows="2" placeholder="输入文件描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="handleSubmitUpload">上传</el-button>
      </template>
    </el-dialog>

    <!-- 预览对话框 -->
    <el-dialog v-model="previewDialogVisible" title="文件预览" width="900px" top="5vh">
      <div class="preview-container">
        <img
          v-if="previewFile && isImageType(previewFile.file_type)"
          :src="previewUrl"
          class="preview-image"
          alt="预览图片"
        />
        <iframe
          v-else-if="previewFile && previewFile.file_type === 'pdf'"
          :src="previewUrl"
          class="preview-pdf"
        />
        <div v-else class="preview-unsupported">
          <el-icon size="64"><Document /></el-icon>
          <p>该文件类型暂不支持预览</p>
          <el-button type="primary" @click="handleDownload">下载文件</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Document } from '@element-plus/icons-vue'
import designFileApi from '@/api/designFile'
import { formatDateTime } from '@/utils'

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  category: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const uploadDialogVisible = ref(false)
const previewDialogVisible = ref(false)
const uploading = ref(false)
const previewFile = ref(null)
const uploadRef = ref(null)
const uploadFormRef = ref(null)
let uploadFile = null

const previewUrl = computed(() => {
  if (!previewFile.value) return ''
  return designFileApi.previewUrl(previewFile.value.id)
})

const uploadForm = reactive({
  category: 'design',
  version: 'V1.0',
  description: ''
})

const uploadRules = {
  category: [
    { required: true, message: '请选择文件分类', trigger: 'change' }
  ]
}

// 获取文件分类名称
const getCategoryName = (category) => {
  const names = {
    'design': '设计图',
    'schematic': '原理图',
    'assembly': '装配图',
    'parts': '零件图',
    'other': '其他'
  }
  return names[category] || category || '-'
}

// 判断是否为图片类型
const isImageType = (type) => {
  return ['jpg', 'jpeg', 'png', 'gif', 'bmp'].includes(type?.toLowerCase())
}

// 获取文件列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await designFileApi.list({
      category: searchForm.category || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

// 重置
const handleReset = () => {
  searchForm.category = ''
  handleSearch()
}

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

// 上传
const handleUpload = () => {
  uploadFile = null
  uploadForm.category = 'design'
  uploadForm.version = 'V1.0'
  uploadForm.description = ''
  uploadDialogVisible.value = true
}

// 文件变化
const handleFileChange = (file) => {
  // 检查文件大小
  if (file.size > 50 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 50MB')
    uploadRef.value.clearFiles()
    return
  }
  uploadFile = file.raw
}

// 移除文件
const handleFileRemove = () => {
  uploadFile = null
}

// 提交上传
const handleSubmitUpload = async () => {
  if (!uploadFile) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  const valid = await uploadFormRef.value.validate().catch(() => false)
  if (!valid) return

  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', uploadFile)
    formData.append('category', uploadForm.category)
    formData.append('version', uploadForm.version)
    formData.append('description', uploadForm.description)

    await designFileApi.upload(formData)
    ElMessage.success('文件上传成功')
    uploadDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Upload failed:', error)
    ElMessage.error(error.message || '上传失败')
  } finally {
    uploading.value = false
  }
}

// 预览
const handlePreview = (row) => {
  previewFile.value = row
  previewDialogVisible.value = true
}

// 下载
const handleDownload = () => {
  if (previewFile.value) {
    const link = document.createElement('a')
    link.href = previewUrl.value
    link.download = previewFile.value.file_name
    link.click()
  }
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除文件"${row.file_name}"吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await designFileApi.delete(row.id)
      ElMessage.success('文件已删除')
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

.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-icon {
  font-size: 24px;
  color: #909399;
}

.icon-pdf {
  color: #f56c6c;
}

.icon-dwg,
.icon-dxf {
  color: #409eff;
}

.icon-jpg,
.icon-jpeg,
.icon-png {
  color: #67c23a;
}

.file-type {
  font-size: 12px;
  font-weight: 500;
  color: #606266;
}

.preview-container {
  height: 70vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.preview-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.preview-pdf {
  width: 100%;
  height: 100%;
  border: none;
}

.preview-unsupported {
  text-align: center;
  color: #909399;
}

.preview-unsupported p {
  margin: 20px 0;
}
</style>
