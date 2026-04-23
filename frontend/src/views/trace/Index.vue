<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">设备追溯</h2>
      <el-button
        v-if="detail.device_serial"
        type="primary"
        :loading="exporting"
        @click="handleExport"
      >
        <el-icon><Download /></el-icon>
        导出追溯报告
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备序列号">
          <el-input
            v-model="searchForm.deviceSerial"
            placeholder="请输入设备序列号（支持扫码）"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button @click="handleSearch" type="primary">查询</el-button>
            </template>
          </el-input>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 追溯详情 -->
    <el-card v-if="detail.device_serial" v-loading="loading">
      <!-- 基本信息 -->
      <template #header>
        <span>设备基本信息</span>
      </template>
      <el-descriptions :column="3" border>
        <el-descriptions-item label="设备序列号">
          <strong>{{ detail.device_serial }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="客户名称">
          {{ detail.customer_name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="设备类型">
          {{ getDeviceTypeName(detail.device_type) }}
        </el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <!-- 定制需求 -->
      <h4><el-icon><Document /></el-icon> 定制需求信息</h4>
      <el-descriptions v-if="detail.demand" :column="3" border>
        <el-descriptions-item label="需求编号">
          {{ detail.demand.demand_code }}
        </el-descriptions-item>
        <el-descriptions-item label="规格参数" :span="2">
          <template v-if="detail.demand.spec_param">
            <span v-for="(val, key) in detail.demand.spec_param" :key="key" :class="'spec-item'">
              {{ key }}: {{ val }}
            </span>
          </template>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="设计要求" :span="3">
          {{ detail.demand.design_require || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <el-empty v-else description="暂无定制需求信息" :image-size="60" />

      <el-divider />

      <!-- 生产工单 -->
      <h4><el-icon><List /></el-icon> 生产工单信息</h4>
      <el-descriptions v-if="detail.work_order" :column="3" border>
        <el-descriptions-item label="工单编号">
          {{ detail.work_order.wo_code }}
        </el-descriptions-item>
        <el-descriptions-item label="工单状态">
          <el-tag :type="getWorkOrderStatusType(detail.work_order.status)">
            {{ getWorkOrderStatusName(detail.work_order.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(detail.work_order.create_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="下发时间">
          {{ formatDateTime(detail.work_order.issue_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="完成时间">
          {{ formatDateTime(detail.work_order.complete_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="工序进度">
          <el-progress
            :percentage="getProcessProgress(detail.work_order.status)"
            :status="getProgressStatus(detail.work_order.status)"
          />
        </el-descriptions-item>
      </el-descriptions>
      <el-empty v-else description="暂无工单信息" :image-size="60" />

      <el-divider />

      <!-- 调试记录 -->
      <h4>
        <el-icon><Setting /></el-icon> 调试记录
        <span class="section-count">({{ detail.debug_records?.length || 0 }} 条)</span>
      </h4>
      <el-table
        v-if="detail.debug_records?.length"
        :data="detail.debug_records"
        stripe
        border
      >
        <el-table-column prop="debug_type_name" label="调试类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getDebugTypeColor(row.debug_type)">{{ row.debug_type_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_time" label="调试时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.debug_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="debug_result" label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="getDebugResultType(row.debug_result)" size="small">
              {{ getDebugResultName(row.debug_result) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_problem" label="问题描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="solve_method" label="解决方法" min-width="150" show-overflow-tooltip />
        <el-table-column label="校验证书" width="120" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.check_certificate" type="success" size="small">
              {{ row.check_certificate }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="暂无调试记录" :image-size="60" />

      <el-divider />

      <!-- 报工记录 -->
      <h4>
        <el-icon><Clock /></el-icon> 报工记录
        <span class="section-count">({{ detail.work_records?.length || 0 }} 条)</span>
      </h4>
      <el-table
        v-if="detail.work_records?.length"
        :data="detail.work_records"
        stripe
        border
      >
        <el-table-column prop="process_name" label="工序" width="120">
          <template #default="{ row }">
            {{ row.process_name || `工序${row.process_id}` }}
          </template>
        </el-table-column>
        <el-table-column prop="report_type_name" label="报工类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getReportTypeColor(row.report_type)" size="small">
              {{ row.report_type_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="good_qty" label="合格数" width="80" align="center">
          <template #default="{ row }">
            <span class="text-success">{{ row.good_qty || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="bad_qty" label="不良数" width="80" align="center">
          <template #default="{ row }">
            <span v-if="row.bad_qty > 0" class="text-danger">{{ row.bad_qty }}</span>
            <span v-else>0</span>
          </template>
        </el-table-column>
        <el-table-column prop="bad_reason" label="不良原因" width="120" show-overflow-tooltip />
        <el-table-column prop="report_time" label="报工时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.report_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="worker_name" label="报工人" width="100" />
      </el-table>
      <el-empty v-else description="暂无报工记录" :image-size="60" />

      <el-divider />

      <!-- 交付信息 -->
      <h4><el-icon><Van /></el-icon> 交付信息</h4>
      <el-descriptions v-if="detail.delivery_info" :column="2" border>
        <el-descriptions-item label="交付时间">
          {{ formatDate(detail.delivery_info.delivery_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="交付地址">
          {{ detail.delivery_info.delivery_address || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="物流信息" :span="2">
          {{ detail.delivery_info.logistics_info || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <el-empty v-else description="暂无交付信息" :image-size="60" />

      <!-- 导出按钮 -->
      <div class="export-actions">
        <el-button type="primary" size="large" :loading="exporting" @click="handleExport">
          <el-icon><Download /></el-icon>
          导出追溯报告 (PDF)
        </el-button>
        <el-button size="large" @click="handleExportJson">
          <el-icon><Document /></el-icon>
          导出追溯数据 (JSON)
        </el-button>
      </div>
    </el-card>

    <el-empty v-else-if="!loading" description="请输入设备序列号进行追溯查询" />
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Download, Document, List, Setting, Clock, Van } from '@element-plus/icons-vue'
import { traceApi } from '@/api/trace'
import { useDictStore } from '@/stores/dict'
import { formatDateTime, formatDate } from '@/utils'

const dictStore = useDictStore()

const loading = ref(false)
const exporting = ref(false)
const searchForm = reactive({
  deviceSerial: ''
})
const detail = ref({})

const getDeviceTypeName = (type) => dictStore.getDeviceTypeName(type)
const getWorkOrderStatusName = (status) => dictStore.getWorkOrderStatusName(status)
const getWorkOrderStatusType = (status) => dictStore.getWorkOrderStatusType(status)

// 获取工序进度百分比
const getProcessProgress = (status) => {
  const progressMap = {
    0: 0,   // 待设计
    1: 15,  // 设计完成
    2: 25,  // 已下发
    3: 40,  // 采购中
    4: 55,  // 组装中
    5: 70,  // 调试中
    6: 85,  // 调试合格
    7: 95,  // 出厂
    8: 100  // 已交付
  }
  return progressMap[status] || 0
}

const getProgressStatus = (status) => {
  if (status >= 6) return 'success'
  if (status >= 4) return 'warning'
  return ''
}

// 调试类型颜色
const getDebugTypeColor = (type) => {
  const colors = {
    'initial': '',
    'aging': 'warning',
    'fine': 'success',
    'check': 'primary'
  }
  return colors[type] || 'info'
}

// 调试结果
const getDebugResultType = (result) => {
  const types = {
    'pass': 'success',
    'fail': 'danger',
    'pending': 'warning'
  }
  return types[result] || 'info'
}

const getDebugResultName = (result) => {
  const names = {
    'pass': '合格',
    'fail': '不合格',
    'pending': '待检'
  }
  return names[result] || result || '-'
}

// 报工类型颜色
const getReportTypeColor = (type) => {
  const colors = {
    1: '',       // 开工
    2: 'success', // 完工
    3: 'danger',  // 不良
    4: 'warning'  // 调试记录
  }
  return colors[type] || 'info'
}

// 查询追溯详情
const handleSearch = async () => {
  if (!searchForm.deviceSerial) {
    ElMessage.warning('请输入设备序列号')
    return
  }
  loading.value = true
  detail.value = {}
  try {
    detail.value = await traceApi.detail(searchForm.deviceSerial)
    if (!detail.value.device_serial) {
      ElMessage.error('未找到该设备序列号的追溯信息')
    }
  } catch (error) {
    console.error('Search failed:', error)
    ElMessage.error('查询失败：' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// 导出PDF报告
const handleExport = async () => {
  if (!searchForm.deviceSerial) {
    ElMessage.warning('请先查询设备信息')
    return
  }
  exporting.value = true
  try {
    await traceApi.downloadPdf(searchForm.deviceSerial)
    ElMessage.success('追溯报告下载成功')
  } catch (error) {
    console.error('Export failed:', error)
    ElMessage.error('导出失败，请稍后重试')
  } finally {
    exporting.value = false
  }
}

// 导出JSON数据
const handleExportJson = async () => {
  if (!searchForm.deviceSerial) {
    ElMessage.warning('请先查询设备信息')
    return
  }
  try {
    const data = await traceApi.export(searchForm.deviceSerial, 'json')
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `追溯数据_${searchForm.deviceSerial}_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('数据导出成功')
  } catch (error) {
    console.error('Export failed:', error)
    ElMessage.error('导出失败，请稍后重试')
  }
}
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-card {
  margin-bottom: 20px;
}

h4 {
  margin: 16px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #303133;
}

.section-count {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
}

.spec-item {
  display: inline-block;
  padding: 2px 8px;
  margin: 2px;
  background: #f4f4f5;
  border-radius: 4px;
  font-size: 12px;
}

.text-success {
  color: #67c23a;
  font-weight: 500;
}

.text-danger {
  color: #f56c6c;
  font-weight: 500;
}

.export-actions {
  margin-top: 24px;
  text-align: center;
  padding: 20px 0;
}
</style>
