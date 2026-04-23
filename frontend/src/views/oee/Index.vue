<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">OEE看板</h2>
      <div class="header-actions">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          @change="handleDateChange"
          style="margin-right: 10px"
        />
        <el-button type="primary" @click="fetchData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- OEE概览 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6">
        <el-card shadow="hover" class="oee-card oee-main">
          <div class="oee-ring">
            <el-progress
              type="dashboard"
              :percentage="oeeData.oee"
              :color="getOeeColor(oeeData.oee)"
              :width="140"
            >
              <template #default>
                <div class="oee-value">{{ oeeData.oee }}%</div>
                <div class="oee-label">OEE</div>
              </template>
            </el-progress>
          </div>
        </el-card>
      </el-col>
      <el-col :span="18">
        <el-row :gutter="15">
          <el-col :span="8">
            <el-card shadow="hover">
              <div class="sub-stat">
                <div class="stat-header">
                  <span>可用率</span>
                  <el-icon color="#409eff"><Timer /></el-icon>
                </div>
                <div class="stat-value primary">{{ oeeData.availability }}%</div>
                <div class="stat-bar">
                  <div class="bar-fill" :style="{ width: oeeData.availability + '%', background: '#409eff' }"></div>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover">
              <div class="sub-stat">
                <div class="stat-header">
                  <span>表现率</span>
                  <el-icon color="#67c23a"><DataLine /></el-icon>
                </div>
                <div class="stat-value success">{{ oeeData.performance }}%</div>
                <div class="stat-bar">
                  <div class="bar-fill" :style="{ width: oeeData.performance + '%', background: '#67c23a' }"></div>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover">
              <div class="sub-stat">
                <div class="stat-header">
                  <span>质量率</span>
                  <el-icon color="#e6a23c"><CircleCheck /></el-icon>
                </div>
                <div class="stat-value warning">{{ oeeData.quality }}%</div>
                <div class="stat-bar">
                  <div class="bar-fill" :style="{ width: oeeData.quality + '%', background: '#e6a23c' }"></div>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="15" style="margin-top: 15px">
          <el-col :span="8">
            <el-card shadow="hover" class="info-card">
              <div class="info-item">
                <span class="info-label">计划时间</span>
                <span class="info-value">{{ oeeData.total_planned_time }} 分钟</span>
              </div>
              <div class="info-item">
                <span class="info-label">实际时间</span>
                <span class="info-value">{{ oeeData.total_actual_time }} 分钟</span>
              </div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover" class="info-card">
              <div class="info-item">
                <span class="info-label">总产量</span>
                <span class="info-value">{{ oeeData.total_output }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">合格品</span>
                <span class="info-value success">{{ oeeData.good_output }}</span>
              </div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card shadow="hover" class="info-card">
              <div class="info-item">
                <span class="info-label">质检总数</span>
                <span class="info-value">{{ oeeData.quality_stats?.total || 0 }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">合格率</span>
                <span class="info-value">{{ oeeData.quality_stats?.pass || 0 }} / {{ oeeData.quality_stats?.fail || 0 }}</span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </el-col>
    </el-row>

    <!-- OEE趋势图 -->
    <el-card style="margin-bottom: 20px">
      <template #header>
        <span>OEE趋势</span>
      </template>
      <div class="chart-container">
        <div v-if="trendData.length" class="trend-chart">
          <div
            v-for="item in trendData"
            :key="item.date"
            class="trend-bar-group"
          >
            <div class="trend-bar-container">
              <div
                class="trend-bar"
                :style="{ height: item.oee + '%', background: getOeeColor(item.oee) }"
                :title="`OEE: ${item.oee}%`"
              >
                <span class="bar-value">{{ item.oee }}</span>
              </div>
            </div>
            <div class="trend-label">{{ item.date.slice(5) }}</div>
          </div>
        </div>
        <el-empty v-else description="暂无趋势数据" />
      </div>
    </el-card>

    <!-- 停机分析和设备对比 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>停机时间分析</span>
          </template>
          <el-table :data="downtimeData" border size="small">
            <el-table-column prop="status_name" label="状态" width="120" />
            <el-table-column prop="count" label="次数" width="80" align="center" />
            <el-table-column prop="total_minutes" label="总时间(分钟)" width="120" align="center">
              <template #default="{ row }">
                {{ row.total_minutes.toFixed(1) }}
              </template>
            </el-table-column>
            <el-table-column label="占比" align="center">
              <template #default="{ row }">
                <div class="percentage-bar">
                  <div class="pct-fill" :style="{ width: row.percentage + '%' }"></div>
                  <span>{{ row.percentage }}%</span>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>设备效率对比</span>
          </template>
          <el-table :data="deviceData" border size="small">
            <el-table-column prop="device" label="设备" min-width="120" />
            <el-table-column prop="wo_count" label="工单数" width="80" align="center" />
            <el-table-column prop="completed_count" label="完成数" width="80" align="center" />
            <el-table-column label="效率" align="center">
              <template #default="{ row }">
                <el-progress
                  :percentage="row.efficiency"
                  :color="getOeeColor(row.efficiency)"
                  :stroke-width="12"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Refresh, Timer, DataLine, CircleCheck } from '@element-plus/icons-vue'
import { scheduleApi, oeeApi } from '@/api/schedule'

const dateRange = ref([])
const loading = ref(false)
const oeeData = reactive({
  oee: 0,
  availability: 0,
  performance: 0,
  quality: 0,
  total_planned_time: 0,
  total_actual_time: 0,
  total_output: 0,
  good_output: 0,
  quality_stats: {}
})

const trendData = ref([])
const downtimeData = ref([])
const deviceData = ref([])

const getOeeColor = (value) => {
  if (value >= 85) return '#67c23a'
  if (value >= 60) return '#e6a23c'
  return '#f56c6c'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {}
    if (dateRange.value?.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }

    const [dashRes, trendRes, downtimeRes, deviceRes] = await Promise.all([
      oeeApi.dashboard(params),
      oeeApi.trend(params),
      oeeApi.downtime(params),
      oeeApi.deviceComparison(params)
    ])

    Object.assign(oeeData, dashRes)
    trendData.value = trendRes.list || []
    downtimeData.value = downtimeRes.list || []
    deviceData.value = deviceRes.list || []
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const handleDateChange = () => {
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.oee-card {
  text-align: center;
  padding: 20px;
}

.oee-ring {
  display: flex;
  justify-content: center;
  align-items: center;
}

.oee-value {
  font-size: 36px;
  font-weight: 700;
  color: #303133;
}

.oee-label {
  font-size: 14px;
  color: #909399;
}

.sub-stat {
  padding: 10px 0;
}

.stat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  color: #606266;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 10px;
}

.stat-value.primary { color: #409eff; }
.stat-value.success { color: #67c23a; }
.stat-value.warning { color: #e6a23c; }

.stat-bar {
  height: 6px;
  background: #f0f0f0;
  border-radius: 3px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s;
}

.info-card {
  padding: 5px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-label {
  color: #909399;
  font-size: 13px;
}

.info-value {
  font-weight: 600;
  color: #303133;
}

.info-value.success {
  color: #67c23a;
}

.chart-container {
  height: 200px;
  overflow-x: auto;
}

.trend-chart {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 100%;
  min-width: 100%;
  padding: 10px 0;
}

.trend-bar-group {
  flex: 1;
  min-width: 30px;
  text-align: center;
}

.trend-bar-container {
  height: 150px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.trend-bar {
  width: 80%;
  min-height: 10px;
  border-radius: 4px 4px 0 0;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  transition: height 0.3s;
  position: relative;
}

.bar-value {
  font-size: 10px;
  color: #fff;
  padding: 2px;
}

.trend-label {
  font-size: 11px;
  color: #909399;
  margin-top: 5px;
}

.percentage-bar {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pct-fill {
  height: 8px;
  background: #409eff;
  border-radius: 4px;
  transition: width 0.3s;
}
</style>
