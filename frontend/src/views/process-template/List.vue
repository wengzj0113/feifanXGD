<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">工序模板管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新增模板
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="模板名称">
          <el-input v-model="searchForm.name" placeholder="请输入模板名称" clearable />
        </el-form-item>
        <el-form-item label="产品型号">
          <el-input v-model="searchForm.productModel" placeholder="请输入产品型号" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 120px">
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="模板名称" min-width="180" />
        <el-table-column prop="product_model" label="产品型号" width="160">
          <template #default="{ row }">
            <el-tag v-if="row.product_model === '__DEFAULT__'" type="info" size="small">全局默认</el-tag>
            <span v-else>{{ row.product_model }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="device_type" label="设备类型" width="120">
          <template #default="{ row }">
            {{ getDeviceTypeName(row.device_type) || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="step_count" label="工序数" width="80" align="center" />
        <el-table-column prop="is_default" label="默认" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_default" type="warning" size="small">默认</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="280">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="warning" link @click="handleCopy(row)">复制</el-button>
            <el-button type="danger" link v-if="!row.is_default" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="工序模板详情" width="600px">
      <el-descriptions v-if="detailData.id" :column="2" border size="small">
        <el-descriptions-item label="模板名称">{{ detailData.name }}</el-descriptions-item>
        <el-descriptions-item label="产品型号">
          <el-tag v-if="detailData.product_model === '__DEFAULT__'" type="info" size="small">全局默认</el-tag>
          <span v-else>{{ detailData.product_model }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="设备类型">{{ getDeviceTypeName(detailData.device_type) || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="detailData.status === 1 ? 'success' : 'info'" size="small">
            {{ detailData.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ detailData.description || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">工序步骤 ({{ detailData.steps?.length || 0 }} 步)</el-divider>
      <el-table v-if="detailData.steps?.length" :data="detailData.steps" border size="small">
        <el-table-column prop="process_order" label="序号" width="60" align="center" />
        <el-table-column prop="process_name" label="工序名称" min-width="120" />
        <el-table-column prop="is_required" label="必做" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_required ? 'danger' : 'info'" size="small">
              {{ row.is_required ? '是' : '可跳' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="default_duration_hours" label="预计工时(h)" width="100" align="center" />
        <el-table-column prop="description" label="说明" />
      </el-table>
      <el-empty v-else description="暂无工序步骤" :image-size="40" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { processTemplateApi } from '@/api/processTemplate'
import { useDictStore } from '@/stores/dict'
import { formatDateTime } from '@/utils'

const router = useRouter()
const dictStore = useDictStore()

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({ name: '', productModel: '', status: null })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

const detailVisible = ref(false)
const detailData = ref({})

const getDeviceTypeName = (type) => dictStore.getDeviceTypeName(type)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await processTemplateApi.list({
      name: searchForm.name || undefined,
      product_model: searchForm.productModel || undefined,
      status: searchForm.status,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list
    pagination.total = res.pagination.total
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.name = ''
  searchForm.productModel = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  router.push('/process-template/edit')
}

const handleDetail = async (row) => {
  try {
    detailData.value = await processTemplateApi.detail(row.id)
    detailVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

const handleEdit = (row) => {
  router.push(`/process-template/edit/${row.id}`)
}

const handleCopy = async (row) => {
  try {
    const { value: newModel } = await ElMessageBox.prompt(
      `复制 "${row.name}"，请输入新产品型号`,
      '复制模板',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        inputPattern: /.+/,
        inputErrorMessage: '产品型号不能为空'
      }
    )
    const detail = await processTemplateApi.detail(row.id)
    await processTemplateApi.create({
      name: detail.name + ' (副本)',
      product_model: newModel,
      device_type: detail.device_type,
      description: detail.description,
      is_default: false,
      steps: detail.steps.map(s => ({
        process_name: s.process_name,
        process_order: s.process_order,
        is_required: s.is_required,
        default_duration_hours: s.default_duration_hours,
        description: s.description
      }))
    })
    ElMessage.success('模板复制成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') console.error('Copy failed:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认删除模板 "${row.name}"？删除后不可恢复。`,
      '删除确认',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' }
    )
    await processTemplateApi.remove(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') console.error('Delete failed:', error)
  }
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
</style>
