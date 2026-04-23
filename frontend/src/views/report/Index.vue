<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">报表中心</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>生产进度报表</span>
            <el-button type="primary" link @click="fetchProductionData">刷新</el-button>
          </template>
          <div ref="productionChartRef" class="chart"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>调试合格率报表</span>
            <el-button type="primary" link @click="fetchDebugData">刷新</el-button>
          </template>
          <div ref="debugChartRef" class="chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>定制需求交付报表</span>
          </template>
          <div class="report-summary">
            <el-statistic title="总需求数" :value="demandData.summary?.total || 0" />
            <el-statistic title="待设计" :value="demandData.summary?.pending || 0" />
            <el-statistic title="设计完成" :value="demandData.summary?.design_complete || 0" />
            <el-statistic title="已下单" :value="demandData.summary?.ordered || 0" />
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>部件库存报表</span>
          </template>
          <div class="report-summary">
            <el-statistic title="部件总数" :value="inventoryData.summary?.total_count || 0" />
            <el-statistic title="库存不足" :value="inventoryData.summary?.low_stock_count || 0" />
            <el-statistic title="库存为0" :value="inventoryData.summary?.out_of_stock_count || 0" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { reportApi } from '@/api/debug'

const productionChartRef = ref()
const debugChartRef = ref()
let productionChart = null
let debugChart = null

const productionData = ref({})
const debugData = ref({})
const demandData = ref({})
const inventoryData = ref({})

const fetchProductionData = async () => {
  try {
    productionData.value = await reportApi.production()
    initProductionChart()
  } catch (error) {
    console.error('Fetch production data failed:', error)
  }
}

const fetchDebugData = async () => {
  try {
    debugData.value = await reportApi.debug()
    initDebugChart()
  } catch (error) {
    console.error('Fetch debug data failed:', error)
  }
}

const initProductionChart = () => {
  if (!productionChartRef.value) return
  productionChart = echarts.init(productionChartRef.value)

  const data = productionData.value.by_status || []
  productionChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: data.map(item => ({
        name: item.status_name,
        value: item.count
      }))
    }]
  })
}

const initDebugChart = () => {
  if (!debugChartRef.value) return
  debugChart = echarts.init(debugChartRef.value)

  const data = debugData.value.by_type || []
  debugChart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.map(item => item.debug_type_name) },
    yAxis: { type: 'value', name: '合格率(%)' },
    series: [{
      type: 'bar',
      data: data.map(item => ({
        value: item.pass_rate,
        itemStyle: { color: item.pass_rate >= 80 ? '#67c23a' : '#e6a23c' }
      }))
    }]
  })
}

onMounted(() => {
  fetchProductionData()
  fetchDebugData()

  window.addEventListener('resize', () => {
    productionChart?.resize()
    debugChart?.resize()
  })
})

onUnmounted(() => {
  productionChart?.dispose()
  debugChart?.dispose()
})
</script>

<style scoped>
.chart {
  height: 300px;
}

.report-summary {
  display: flex;
  justify-content: space-around;
}
</style>
