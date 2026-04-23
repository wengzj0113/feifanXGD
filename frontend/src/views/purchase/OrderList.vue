<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">采购订单管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新建订单
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="订单编号">
          <el-input v-model="searchForm.poCode" placeholder="输入订单编号" clearable />
        </el-form-item>
        <el-form-item label="供应商">
          <el-input v-model="searchForm.supplierName" placeholder="输入供应商名称" clearable />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="已提交" value="submitted" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="已发货" value="shipped" />
            <el-option label="已到货" value="received" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 订单列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="po_code" label="订单编号" width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.po_code }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="supplier_name" label="供应商" width="150" show-overflow-tooltip />
        <el-table-column prop="po_type_name" label="采购类型" width="100" />
        <el-table-column prop="amount" label="订单金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount">{{ formatAmount(row.amount, row.currency) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="order_date" label="下单日期" width="110">
          <template #default="{ row }">
            {{ formatDate(row.order_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="expected_date" label="预计交货" width="110">
          <template #default="{ row }">
            <span :class="{ 'text-warning': isExpiringSoon(row.expected_date) }">
              {{ formatDate(row.expected_date) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="订单状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="payment_status" label="付款状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getPaymentType(row.payment_status)" size="small">
              {{ row.payment_status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button type="success" link v-if="row.status === 'draft'" @click="handleConfirm(row)">
              确认
            </el-button>
            <el-button type="warning" link v-if="row.status === 'confirmed'" @click="handleReceive(row)">
              到货
            </el-button>
            <el-button type="danger" link v-if="['draft', 'submitted'].includes(row.status)" @click="handleCancel(row)">
              取消
            </el-button>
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

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="采购订单详情" width="800px">
      <el-descriptions v-if="currentOrder" :column="2" border>
        <el-descriptions-item label="订单编号" :span="2">
          <strong>{{ currentOrder.po_code }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="供应商">
          {{ currentOrder.supplier_name }}
        </el-descriptions-item>
        <el-descriptions-item label="采购类型">
          {{ currentOrder.po_type_name }}
        </el-descriptions-item>
        <el-descriptions-item label="订单金额">
          <strong>{{ formatAmount(currentOrder.amount, currentOrder.currency) }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="下单日期">
          {{ formatDate(currentOrder.order_date) }}
        </el-descriptions-item>
        <el-descriptions-item label="预计交货">
          {{ formatDate(currentOrder.expected_date) }}
        </el-descriptions-item>
        <el-descriptions-item label="实际到货">
          {{ formatDate(currentOrder.actual_date) || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="订单状态">
          <el-tag :type="getStatusType(currentOrder.status)">
            {{ currentOrder.status_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="付款状态">
          <el-tag :type="getPaymentType(currentOrder.payment_status)">
            {{ currentOrder.payment_status_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="联系人">
          {{ currentOrder.contact || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="联系电话">
          {{ currentOrder.phone || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="收货地址" :span="2">
          {{ currentOrder.delivery_address || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentOrder.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 订单明细 -->
      <el-divider v-if="currentOrder?.items?.length" content-position="left">订单明细</el-divider>
      <el-table
        v-if="currentOrder?.items?.length"
        :data="currentOrder.items"
        border
        size="small"
      >
        <el-table-column prop="part_code" label="部件编号" width="120" />
        <el-table-column prop="part_name" label="部件名称" min-width="120" />
        <el-table-column prop="spec" label="规格" width="100" show-overflow-tooltip />
        <el-table-column prop="unit" label="单位" width="60" align="center" />
        <el-table-column prop="quantity" label="数量" width="80" align="right" />
        <el-table-column prop="received_qty" label="已到货" width="80" align="right" />
        <el-table-column prop="unit_price" label="单价" width="100" align="right">
          <template #default="{ row }">
            ¥{{ row.unit_price }}
          </template>
        </el-table-column>
        <el-table-column prop="subtotal" label="小计" width="100" align="right">
          <template #default="{ row }">
            <strong>¥{{ row.subtotal }}</strong>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" v-if="currentOrder?.status === 'draft'" @click="handleConfirm(currentOrder); detailVisible = false">
          确认订单
        </el-button>
        <el-button type="warning" v-if="currentOrder?.status === 'confirmed'" @click="handleReceive(currentOrder); detailVisible = false">
          确认到货
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import purchaseApi from '@/api/purchase'
import { formatDateTime, formatDate } from '@/utils'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  poCode: '',
  supplierName: '',
  status: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const detailVisible = ref(false)
const currentOrder = ref(null)

// 格式化金额
const formatAmount = (amount, currency = 'CNY') => {
  const symbol = currency === 'USD' ? '$' : currency === 'EUR' ? '€' : '¥'
  return `${symbol}${Number(amount || 0).toLocaleString()}`
}

// 获取状态标签类型
const getStatusType = (status) => {
  const types = {
    'draft': 'info',
    'submitted': 'warning',
    'confirmed': 'primary',
    'shipped': 'warning',
    'received': 'success',
    'cancelled': 'danger'
  }
  return types[status] || 'info'
}

// 获取付款状态标签类型
const getPaymentType = (status) => {
  const types = {
    'unpaid': 'danger',
    'partial': 'warning',
    'paid': 'success'
  }
  return types[status] || 'info'
}

// 判断是否即将到期
const isExpiringSoon = (date) => {
  if (!date) return false
  const expDate = new Date(date)
  const now = new Date()
  const diffDays = (expDate - now) / (1000 * 60 * 60 * 24)
  return diffDays > 0 && diffDays <= 3
}

// 获取订单列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await purchaseApi.orderList({
      po_code: searchForm.poCode || undefined,
      supplier_name: searchForm.supplierName || undefined,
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
  searchForm.poCode = ''
  searchForm.supplierName = ''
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

// 新建订单
const handleCreate = () => {
  router.push('/purchase/order/create')
}

// 查看详情
const handleView = async (row) => {
  try {
    currentOrder.value = await purchaseApi.orderDetail(row.id)
    detailVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

// 确认订单
const handleConfirm = async (row) => {
  try {
    await purchaseApi.confirmOrder(row.id)
    ElMessage.success('订单已确认')
    fetchData()
    detailVisible.value = false
  } catch (error) {
    console.error('Confirm failed:', error)
    ElMessage.error(error.message || '操作失败')
  }
}

// 确认到货
const handleReceive = async (row) => {
  try {
    await purchaseApi.receiveOrder(row.id)
    ElMessage.success('已确认到货并入库')
    fetchData()
    detailVisible.value = false
  } catch (error) {
    console.error('Receive failed:', error)
    ElMessage.error(error.message || '操作失败')
  }
}

// 取消订单
const handleCancel = (row) => {
  ElMessageBox.confirm(
    `确定要取消订单"${row.po_code}"吗？`,
    '取消订单',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await purchaseApi.cancelOrder(row.id)
      ElMessage.success('订单已取消')
      fetchData()
    } catch (error) {
      console.error('Cancel failed:', error)
      ElMessage.error(error.message || '操作失败')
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

.amount {
  color: #f56c6c;
  font-weight: 600;
}

.text-warning {
  color: #e6a23c;
  font-weight: 500;
}
</style>
