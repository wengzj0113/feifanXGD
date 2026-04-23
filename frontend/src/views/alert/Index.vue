<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">交期预警</h2>
      <div class="header-actions">
        <el-select v-model="selectedLine" placeholder="选择产线" clearable @change="fetchWarnings" style="width: 160px">
          <el-option label="全部产线" :value="null" />
          <el-option v-for="line in lineOptions" :key="line.id" :label="line.name" :value="line.id" />
        </el-select>
        <el-select v-model="selectedLevel" placeholder="预警级别" clearable @change="fetchWarnings" style="width: 140px">
          <el-option label="已超期" value="overdue" />
          <el-option label="紧急" value="critical" />
          <el-option label="预警" value="warning" />
          <el-option label="提醒" value="notice" />
        </el-select>
        <el-button @click="fetchWarnings">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 汇总卡片 -->
    <el-row :gutter="16" style="margin-bottom: 20px">
      <el-col :span="6">
        <div class="summary-card" style="border-left-color: #F5222D" @click="selectedLevel = 'overdue'; fetchWarnings()">
          <div class="summary-value text-danger">{{ overdueSummary.total_overdue }}</div>
          <div class="summary-label">已超期工单</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card" style="border-left-color: #FF4D4F">
          <div class="summary-value text-critical">{{ distribution['1-3天'] }}</div>
          <div class="summary-label">超期1-3天</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card" style="border-left-color: #FAAD14">
          <div class="summary-value text-warning">{{ distribution['4-7天'] + distribution['8-15天'] }}</div>
          <div class="summary-label">超期4-15天</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="summary-card" style="border-left-color: #1890FF">
          <div class="summary-value text-info">{{ upcomingCount }}</div>
          <div class="summary-label">本周待交付</div>
        </div>
      </el-col>
    </el-row>

    <!-- 预警列表 -->
    <el-card>
      <el-table :data="warnings" v-loading="loading" stripe>
        <el-table-column label="工单" prop="wo_code" width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="goToWorkOrder(row.wo_id)">{{ row.wo_code }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="产品" prop="product_name" min-width="150" show-overflow-tooltip />
        <el-table-column label="产线" prop="line_name" width="120" />
        <el-table-column label="计划完成" prop="plan_finish_date" width="110" />
        <el-table-column label="预警级别" width="100">
          <template #default="{ row }">
            <el-tag :color="row.level_color" style="border: none; color: #fff">
              {{ row.level_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="剩余/超期天数" width="130" align="center">
          <template #default="{ row }">
            <span :class="levelClass(row.warning_level)" style="font-weight: 600">
              {{ row.days_left < 0 ? `超期${Math.abs(row.days_left)}天` : `剩${row.days_left}天` }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="工序进度" width="150">
          <template #default="{ row }">
            <el-progress
              :percentage="row.progress"
              :color="progressColor(row.progress)"
              :stroke-width="8"
            />
            <span style="font-size: 11px; color: #999">{{ row.process_completed }}/{{ row.process_total }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" prop="status_name" width="90" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="goToWorkOrder(row.wo_id)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 16px"
        @size-change="fetchWarnings"
        @current-change="fetchWarnings"
      />
    </el-card>

    <!-- 未来7天预测 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>未来7天待交付预测</span>
      </template>
      <el-row :gutter="16">
        <el-col
          v-for="day in forecast"
          :key="day.date"
          :span="3"
          class="forecast-col"
        >
          <div class="forecast-date">{{ formatDateLabel(day.date) }}</div>
          <div class="forecast-count" :class="day.count > 3 ? 'high' : ''">{{ day.count }}</div>
          <div class="forecast-label">工单</div>
          <div v-if="day.orders && day.orders.length > 0" class="forecast-items">
            <div
              v-for="order in day.orders.slice(0, 3)"
              :key="order.wo_id"
              class="forecast-item"
              :class="{ 'priority-high': order.priority === 3 }"
              @click="goToWorkOrder(order.wo_id)"
            >
              {{ order.wo_code }}
            </div>
            <div v-if="day.orders.length > 3" class="forecast-more">
              +{{ day.orders.length - 3 }} 更多
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { alertApi } from '@/api/alert'

const router = useRouter()

const loading = ref(false)
const warnings = ref([])
const selectedLine = ref(null)
const selectedLevel = ref(null)
const lineOptions = ref([])
const overdueSummary = ref({ total_overdue: 0 })
const distribution = ref({ '1-3天': 0, '4-7天': 0, '8-15天': 0, '15天以上': 0 })
const forecast = ref([])
const pagination = ref({ page: 1, page_size: 20, total: 0 })
const upcomingCount = ref(0)

const levelClass = (level) => ({
  overdue: 'text-danger',
  critical: 'text-critical',
  warning: 'text-warning',
  notice: 'text-info'
}[level] || '')

const progressColor = (pct) => {
  if (pct >= 80) return '#52C41A'
  if (pct >= 50) return '#FAAD14'
  return '#F5222D'
}

const formatDateLabel = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const today = new Date()
  const diff = Math.floor((date - today) / 86400000)
  if (diff === 0) return '今天'
  if (diff === 1) return '明天'
  if (diff < 7) return `${diff}天后`
  return dateStr.slice(5)
}

const fetchWarnings = async () => {
  loading.value = true
  try {
    const params = {
      line_id: selectedLine.value,
      warning_level: selectedLevel.value,
      page: pagination.value.page,
      page_size: pagination.value.page_size,
    }
    const [warnRes, summaryRes] = await Promise.allSettled([
      alertApi.getDeliveryWarnings(params),
      alertApi.getOverdueSummary(selectedLine.value ? { line_id: selectedLine.value } : {}),
    ])

    if (warnRes.status === 'fulfilled') {
      const d = warnRes.value?.data || warnRes.value || {}
      warnings.value = d.list || []
      pagination.value.total = d.pagination?.total || 0
    }
    if (summaryRes.status === 'fulfilled') {
      const s = summaryRes.value?.data || summaryRes.value || {}
      overdueSummary.value.total_overdue = s.total_overdue || 0
      distribution.value = s.distribution || distribution.value
    }
  } catch (e) {
    ElMessage.error('获取预警数据失败')
  } finally {
    loading.value = false
  }
}

const fetchForecast = async () => {
  try {
    const params = selectedLine.value ? { line_id: selectedLine.value, days: 7 } : { days: 7 }
    const res = await alertApi.getWeeklyForecast(params)
    const data = res?.data || res || {}
    forecast.value = data.forecast || []
    upcomingCount.value = data.summary?.total_count || 0
  } catch {}
}

const goToWorkOrder = (woId) => {
  router.push(`/work-order/${woId}`)
}

onMounted(() => {
  fetchWarnings()
  fetchForecast()
})
</script>

<style scoped>
.page-container { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; margin: 0; }
.header-actions { display: flex; gap: 10px; }

.summary-card {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  border-left: 4px solid #ccc;
  cursor: pointer;
  transition: all 0.2s;
}
.summary-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.summary-value { font-size: 28px; font-weight: 700; }
.summary-label { font-size: 13px; color: #666; margin-top: 4px; }

.text-danger { color: #F5222D; }
.text-critical { color: #FF4D4F; }
.text-warning { color: #FAAD14; }
.text-info { color: #1890FF; }

.forecast-col {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 12px 8px;
  text-align: center;
  min-width: 0;
}
.forecast-date { font-size: 12px; color: #666; font-weight: 600; }
.forecast-count {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  margin: 4px 0;
}
.forecast-count.high { color: #F5222D; }
.forecast-label { font-size: 11px; color: #999; }
.forecast-items { margin-top: 8px; }
.forecast-item {
  font-size: 11px;
  background: #e6f7ff;
  color: #1890ff;
  border-radius: 3px;
  padding: 2px 4px;
  margin-bottom: 3px;
  cursor: pointer;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.forecast-item.priority-high { background: #fff1f0; color: #F5222D; }
.forecast-more { font-size: 11px; color: #999; }
</style>
