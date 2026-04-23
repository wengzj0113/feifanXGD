<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">供应商管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新增供应商
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="供应商名称">
          <el-input v-model="searchForm.name" placeholder="输入供应商名称" clearable />
        </el-form-item>
        <el-form-item label="合作状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="合作中" value="active" />
            <el-option label="暂停" value="suspended" />
            <el-option label="终止" value="terminated" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 供应商列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="supplier_code" label="供应商编号" width="120" />
        <el-table-column prop="name" label="供应商名称" min-width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="contact" label="联系人" width="100" />
        <el-table-column prop="phone" label="联系电话" width="120" />
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip />
        <el-table-column prop="products" label="主营产品" min-width="150" show-overflow-tooltip />
        <el-table-column prop="status" label="合作状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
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

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑供应商' : '新增供应商'"
      width="600px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="供应商名称" prop="name">
          <el-input v-model="form.name" placeholder="输入供应商名称" />
        </el-form-item>
        <el-form-item label="联系人" prop="contact">
          <el-input v-model="form.contact" placeholder="输入联系人姓名" />
        </el-form-item>
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="form.phone" placeholder="输入联系电话" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="输入邮箱地址" />
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" placeholder="输入供应商地址" />
        </el-form-item>
        <el-form-item label="主营产品">
          <el-input v-model="form.products" placeholder="输入主营产品" />
        </el-form-item>
        <el-form-item label="合作状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择" style="width: 100%">
            <el-option label="合作中" value="active" />
            <el-option label="暂停" value="suspended" />
            <el-option label="终止" value="terminated" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="供应商详情" width="600px">
      <el-descriptions v-if="currentSupplier" :column="2" border>
        <el-descriptions-item label="供应商编号">
          <strong>{{ currentSupplier.supplier_code }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="供应商名称">
          {{ currentSupplier.name }}
        </el-descriptions-item>
        <el-descriptions-item label="联系人">
          {{ currentSupplier.contact || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="联系电话">
          {{ currentSupplier.phone || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="邮箱" :span="2">
          {{ currentSupplier.email || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="地址" :span="2">
          {{ currentSupplier.address || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="主营产品" :span="2">
          {{ currentSupplier.products || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="合作状态">
          <el-tag :type="getStatusType(currentSupplier.status)">
            {{ currentSupplier.status_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(currentSupplier.create_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentSupplier.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleEdit(currentSupplier); detailVisible = false">
          编辑
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import purchaseApi from '@/api/purchase'
import { formatDateTime } from '@/utils'

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  name: '',
  status: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const detailVisible = ref(false)
const submitting = ref(false)
const isEdit = ref(false)
const currentSupplier = ref(null)
const formRef = ref(null)

const form = reactive({
  id: null,
  name: '',
  contact: '',
  phone: '',
  email: '',
  address: '',
  products: '',
  status: 'active',
  remark: ''
})

const rules = {
  name: [
    { required: true, message: '请输入供应商名称', trigger: 'blur' }
  ]
}

// 获取状态标签类型
const getStatusType = (status) => {
  const types = {
    'active': 'success',
    'suspended': 'warning',
    'terminated': 'info'
  }
  return types[status] || 'info'
}

// 获取供应商列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await purchaseApi.supplierList({
      name: searchForm.name || undefined,
      status: searchForm.status || undefined,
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
  searchForm.name = ''
  searchForm.status = ''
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

// 新增
const handleCreate = () => {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    name: '',
    contact: '',
    phone: '',
    email: '',
    address: '',
    products: '',
    status: 'active',
    remark: ''
  })
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    name: row.name,
    contact: row.contact,
    phone: row.phone,
    email: row.email,
    address: row.address,
    products: row.products,
    status: row.status,
    remark: row.remark
  })
  dialogVisible.value = true
}

// 查看详情
const handleView = (row) => {
  currentSupplier.value = row
  detailVisible.value = true
}

// 提交表单
const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await purchaseApi.updateSupplier(form)
      ElMessage.success('供应商更新成功')
    } else {
      // 新增时自动生成编号
      await purchaseApi.createSupplier(form)
      ElMessage.success('供应商创建成功')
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
    `确定要删除供应商"${row.name}"吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    // 实际项目中应调用删除API
    ElMessage.info('删除功能开发中')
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
</style>
