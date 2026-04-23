<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">质量统计报表</h2>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item label="检验类型">
          <el-select v-model="searchForm.inspectionType" placeholder="全部" clearable style="width: 150px">
            <el-option label="来料检验(IQC)" value="iqc" />
            <el-option label="过程检验(PQC)" value="pqc" />
            <el-option label="出货检验(OQC)" value="oqc" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 统计概览 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon total"><el-icon><Box /></el-icon></div>
          <div class="stat-content">
            <div class="stat-value">{{ statistics.summary?.total || 0 }}</div>
            <div class="stat-label">检验总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon pass"><el-icon><CircleCheck /></el-icon></div>
          <div class="stat-content">
            <div class="stat-value">{{ statistics.summary?.pass || 0 }}</div>
            <div class="stat-label">合格数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon fail"><el-icon><CircleClose /></el-icon></div>
          <div class="stat-content">
            <div class="stat-value">{{ statistics.summary?.fail || 0 }}</div>
            <div class="stat-label">不合格数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon rate"><el-icon><DataLine /></el-icon></div>
          <div class="stat-content">
            <div class="stat-value">{{ statistics.summary?.pass_rate || 0 }}%</div>
            <div class="stat-label">合格率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 按类型统计 -->
    <el-card class="type-card">
      <template #header>
        <span>按检验类型统计</span>
      </template>
      <el-table :data="typeStats" border>
        <el-table-column prop="type_name" label="检验类型" width="150" />
        <el-table-column prop="total" label="检验总数" width="120" align="center" />
        <el-table-column prop="pass" label="合格数" width="120" align="center" />
        <el-table-column prop="fail" label="不合格数" width="120" align="center" />
        <el-table-column prop="concession" label="让步接收" width="120" align="center" />
        <el-table-column prop="pass_rate" label="合格率" width="120" align="center">
          <template #default="{ row }">
            <el-progress :percentage="row.pass_rate" :color="getProgressColor(row.pass_rate)" />
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 趋势图表 -->
    <el-card class="chart-card">
      <template #header>
        <span>质量趋势</span>
      </template>
      <div class="chart-placeholder">
        <el-empty description="图表展示区域 - 可集成 ECharts 实现趋势可视化" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { Box, CircleCheck, CircleClose, DataLine } from '@element-plus/icons-vue'
import { qualityApi } from '@/api/quality'

const searchForm = reactive({
  dateRange: null,
  inspectionType: ''
})

const statistics = ref({ summary: {}, by_type: {} })

const typeStats = computed(() => {
  const byType = statistics.value.by_type || {}
  const typeMap = {
    iqc: { type_name: '来料检验(IQC)' },
    pqc: { type_name: '过程检验(PQC)' },
    oqc: { type_name: '出货检验(OQC)' }
  }

  return ['iqc', 'pqc', 'oqc'].map(type => ({
    ...typeMap[type],
    ...byType[type],
    pass_rate: byType[type]?.pass_rate || 0
  }))
})

const getProgressColor = (rate) => {
  if (rate >= 90) return '#67c23a'
  if (rate >= 70) return '#e6a23c'
  return '#f56c6c'
}

const fetchStatistics = async () => {
  try {
    const params = {}
    if (searchForm.dateRange?.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }
    if (searchForm.inspectionType) {
      params.inspection_type = searchForm.inspectionType
    }

    const res = await qualityApi.statistics(params)
    statistics.value = res
  } catch (error) {
    console.error('Fetch statistics failed:', error)
  }
}

const handleSearch = () => {
  fetchStatistics()
}

const handleReset = () => {
  searchForm.dateRange = null
  searchForm.inspectionType = ''
  fetchStatistics()
}

onMounted(() => {
  fetchStatistics()
})
</script>

<style scoped>
.page-header {
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.search-card {
  margin-bottom: 20px;
}

.stat-row {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  font-size: 28px;
}

.stat-icon.total {
  background: #e6f7ff;
  color: #1890ff;
}

.stat-icon.pass {
  background: #f6ffed;
  color: #52c41a;
}

.stat-icon.fail {
  background: #fff1f0;
  color: #ff4d4f;
}

.stat-icon.rate {
  background: #fff7e6;
  color: #faad14;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.type-card {
  margin-bottom: 20px;
}

.chart-card {
  margin-bottom: 20px;
}

.chart-placeholder {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
