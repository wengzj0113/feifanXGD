<template>
  <div class="dashboard">
    <div class="page-header">
      <h2 class="page-title">生产概览</h2>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon total">
            <el-icon><Document /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalWo }}</div>
            <div class="stat-label">总工单数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon in-progress">
            <el-icon><Loading /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.inProgressWo }}</div>
            <div class="stat-label">生产中</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon completed">
            <el-icon><SuccessFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.completedWo }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon warning">
            <el-icon><WarningFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.delayedWo }}</div>
            <div class="stat-label">延期告警</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>工单进度分布</span>
          </template>
          <div ref="statusChartRef" class="chart"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>设备类型分布</span>
          </template>
          <div ref="deviceChartRef" class="chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近工单 -->
    <el-card class="recent-card">
      <template #header>
        <span>最近工单进度</span>
      </template>
      <el-table :data="recentOrders" style="width: 100%">
        <el-table-column prop="wo_code" label="工单编号" width="150" />
        <el-table-column prop="customer_name" label="客户名称" width="120" />
        <el-table-column prop="device_type" label="设备类型" width="120" />
        <el-table-column prop="status_name" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 库存预警 -->
    <el-card class="alert-card">
      <template #header>
        <span>库存预警</span>
      </template>
      <el-alert
        v-for="part in lowStockParts"
        :key="part.id"
        :title="'部件「' + part.part_name + '」库存不足，当前' + part.stock + '，安全库存' + part.safety_stock"
        type="warning"
        :closable="false"
        show-icon
        class="alert-item"
      />
      <el-empty v-if="lowStockParts.length === 0" description="暂无库存预警" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { Document, Loading, SuccessFilled, WarningFilled } from '@element-plus/icons-vue'
import { reportApi } from '@/api/report'
import { workOrderApi } from '@/api/workOrder'

const router = useRouter()

const stats = reactive({
  totalWo: 0,
  inProgressWo: 0,
  completedWo: 0,
  delayedWo: 0
})

const recentOrders = ref([])
const lowStockParts = ref([])

let statusChart = null
let deviceChart = null
const statusChartRef = ref()
const deviceChartRef = ref()
const resizeHandler = ref(null)

const STATUS_MAP = {
  0: '待设计', 1: '设计完成', 2: '已下发', 3: '采购中',
  4: '组装中', 5: '调试中', 6: '调试合格', 7: '出厂', 8: '已交付'
}

const getStatusType = (status) => {
  const types = { 0: 'info', 2: 'warning', 4: 'primary', 6: 'success', 8: 'success' }
  return types[status] || 'info'
}

const viewDetail = (row) => {
  router.push(`/work-order/${row.id}`)
}

const fetchDashboardData = async () => {
  try {
    // Fetch production report
    const prodRes = await reportApi.production()
    const data = prodRes.data || prodRes
    stats.totalWo = data.summary.total_wo
    stats.completedWo = data.summary.completed_wo
    stats.inProgressWo = data.summary.in_progress_wo

    // Fetch inventory report for alerts
    const invRes = await reportApi.inventory()
    const invData = invRes.data || invRes
    lowStockParts.value = invData.low_stock_parts || []

    // Fetch recent work orders
    const woRes = await workOrderApi.list({ page: 1, page_size: 5 })
    const woData = woRes.data || woRes
    recentOrders.value = (woData.list || []).map(wo => ({
      ...wo,
      customer_name: wo.customer_name || '-',
      status_name: STATUS_MAP[wo.status] || '未知'
    }))

    // Update charts with real data
    updateCharts(data)
  } catch (error) {
    console.error('Failed to load dashboard data:', error)
  }
}

const updateCharts = (reportData) => {
  if (statusChart && reportData.by_status) {
    statusChart.setOption({
      series: [{
        data: reportData.by_status.map(s => ({
          value: s.count,
          name: s.status_name
        }))
      }]
    })
  }

  if (deviceChart && reportData.by_device_type) {
    const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399']
    deviceChart.setOption({
      xAxis: { data: reportData.by_device_type.map(d => d.device_type || '未分类') },
      series: [{
        data: reportData.by_device_type.map((d, i) => ({
          value: d.total,
          itemStyle: { color: colors[i % colors.length] }
        }))
      }]
    })
  }
}

const initCharts = () => {
  // 工单状态分布图
  statusChart = echarts.init(statusChartRef.value)
  statusChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: []
    }]
  })

  // 设备类型分布图
  deviceChart = echarts.init(deviceChartRef.value)
  deviceChart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: [] },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: []
    }]
  })
}

onMounted(() => {
  initCharts()
  fetchDashboardData()
  resizeHandler.value = () => {
    statusChart?.resize()
    deviceChart?.resize()
  }
  window.addEventListener('resize', resizeHandler.value)
})

onUnmounted(() => {
  if (resizeHandler.value) {
    window.removeEventListener('resize', resizeHandler.value)
  }
  statusChart?.dispose()
  deviceChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.page-header {
  margin-bottom: 20px;
}

.page-title {
  font-size: 18px;
  font-weight: 500;
}

.stat-cards {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 10px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: #fff;
  margin-right: 15px;
}

.stat-icon.total { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-icon.in-progress { background: linear-gradient(135deg, #409eff, #66b1ff); }
.stat-icon.completed { background: linear-gradient(135deg, #67c23a, #85ce61); }
.stat-icon.warning { background: linear-gradient(135deg, #e6a23c, #ebb563); }

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.chart-row {
  margin-bottom: 20px;
}

.chart-card, .recent-card, .alert-card {
  margin-bottom: 20px;
}

.chart {
  height: 300px;
}

.alert-item {
  margin-bottom: 10px;
}
</style>
