<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">计件工资统计</h2>
      <div class="header-actions">
        <el-button @click="handleGenerate" :loading="generating">
          <el-icon><Refresh /></el-icon>
          生成工资记录
        </el-button>
        <el-button type="primary" @click="router.push('/piece-rate/worker')">
          <el-icon><User /></el-icon>
          工人明细
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">工人总数</div>
            <div class="stat-value">{{ statistics.summary?.total_workers || 0 }} 人</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">工资总额</div>
            <div class="stat-value highlight">¥{{ (statistics.summary?.total_amount || 0).toFixed(2) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">平均工资</div>
            <div class="stat-value">
              ¥{{ ((statistics.summary?.total_amount || 0) / (statistics.summary?.total_workers || 1)).toFixed(2) }}
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">记录总数</div>
            <div class="stat-value">{{ pagination.total }} 条</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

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
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表区域 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="worker_name" label="工人姓名" width="150" />
        <el-table-column prop="record_count" label="报工次数" width="120" align="center" />
        <el-table-column prop="total_qty" label="完成数量" width="120" align="center" />
        <el-table-column prop="total_amount" label="工资总额" width="150" align="right">
          <template #default="{ row }">
            <span class="amount">¥{{ row.total_amount.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleViewDetail(row)">查看明细</el-button>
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

    <!-- 生成记录对话框 -->
    <el-dialog
      v-model="generateDialogVisible"
      title="生成工资记录"
      width="400px"
    >
      <el-form label-width="100px">
        <el-form-item label="月份">
          <el-date-picker
            v-model="generateForm.month"
            type="month"
            placeholder="选择月份"
            value-format="YYYY-MM"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="generateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmGenerate" :loading="generating">确定生成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, User } from '@element-plus/icons-vue'
import { pieceRateApi } from '@/api/pieceRate'

const router = useRouter()

const loading = ref(false)
const generating = ref(false)
const tableData = ref([])
const statistics = ref({})
const searchForm = reactive({
  month: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const generateDialogVisible = ref(false)
const generateForm = reactive({
  month: ''
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await pieceRateApi.statistics({
      month: searchForm.month || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list
    statistics.value = res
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
  searchForm.month = ''
  handleSearch()
}

const handleViewDetail = (row) => {
  router.push(`/piece-rate/worker/${row.worker_id}?month=${searchForm.month || ''}`)
}

const handleGenerate = () => {
  generateForm.month = ''
  generateDialogVisible.value = true
}

const confirmGenerate = async () => {
  generating.value = true
  try {
    const res = await pieceRateApi.generate({
      month: generateForm.month || undefined
    })
    ElMessage.success(`已生成 ${res.generated_count} 条工资记录，总金额 ¥${res.total_amount.toFixed(2)}`)
    generateDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Generate failed:', error)
  } finally {
    generating.value = false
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
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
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
