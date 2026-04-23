<template>
  <div class="page-container">
    <div class="page-header">
      <el-button @click="router.push('/piece-rate/statistics')">
        <el-icon><ArrowLeft /></el-icon>
        返回统计
      </el-button>
      <h2 class="page-title">{{ workerName }} - 工资明细</h2>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="月份">
          <el-date-picker
            v-model="searchForm.month"
            type="month"
            placeholder="选择月份"
            value-format="YYYY-MM"
            style="width: 150px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">报工次数</div>
            <div class="stat-value">{{ pagination.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">完成数量</div>
            <div class="stat-value">{{ totalQty }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">工资总额</div>
            <div class="stat-value highlight">¥{{ totalAmount.toFixed(2) }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 列表区域 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="wo_code" label="工单编号" width="150" />
        <el-table-column prop="process_name" label="工序名称" min-width="150" />
        <el-table-column prop="good_qty" label="良品数量" width="100" align="center" />
        <el-table-column prop="unit_price" label="单价" width="100" align="right">
          <template #default="{ row }">
            ¥{{ row.unit_price.toFixed(4) }}
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="工资金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount">¥{{ row.amount.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="calculate_date" label="计算日期" width="120" />
        <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column prop="create_time" label="创建时间" width="180" />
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
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import { pieceRateApi } from '@/api/pieceRate'

const route = useRoute()
const router = useRouter()

const workerId = computed(() => parseInt(route.params.workerId))
const workerName = ref('')

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  month: route.query.month || ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const totalQty = computed(() => {
  return tableData.value.reduce((sum, item) => sum + item.good_qty, 0)
})

const totalAmount = computed(() => {
  return tableData.value.reduce((sum, item) => sum + item.amount, 0)
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await pieceRateApi.workerDetail(workerId.value, {
      month: searchForm.month || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    workerName.value = res.worker?.name || ''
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
.page-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
}

.stat-cards {
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.stat-value.highlight {
  color: #67c23a;
}

.amount {
  color: #67c23a;
  font-weight: 600;
}

.search-card {
  margin-bottom: 20px;
}
</style>
