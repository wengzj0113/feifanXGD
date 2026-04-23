<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">审批任务</h2>
    </div>

    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="我的待审批" name="pending">
        <template #label>
          <span>我的待审批 <el-badge :value="pendingCount" :max="99" /></span>
        </template>
      </el-tab-pane>
      <el-tab-pane label="我提交的" name="submitted" />
      <el-tab-pane label="审批历史" name="history" />
    </el-tabs>

    <!-- 待审批列表 -->
    <el-card v-if="activeTab === 'pending'">
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="biz_type_name" label="类型" width="120" />
        <el-table-column label="关联单据" width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="handleViewBiz(row)">
              #{{ row.biz_id }} {{ row.biz_type_name }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column prop="applicant_name" label="申请人" width="100" />
        <el-table-column prop="step" label="步骤" width="120">
          <template #default="{ row }">
            第 {{ row.step }} / {{ row.total_steps }} 步
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="申请原因" min-width="200" show-overflow-tooltip />
        <el-table-column prop="create_time" label="申请时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button type="success" link @click="handleApprove(row)">同意</el-button>
            <el-button type="danger" link @click="handleReject(row)">驳回</el-button>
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

    <!-- 我提交的 -->
    <el-card v-if="activeTab === 'submitted'">
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="biz_type_name" label="类型" width="120" />
        <el-table-column label="关联单据" width="150">
          <template #default="{ row }">
            #{{ row.biz_id }}
          </template>
        </el-table-column>
        <el-table-column prop="step" label="进度" width="120">
          <template #default="{ row }">
            第 {{ row.step }} / {{ row.total_steps }} 步
          </template>
        </el-table-column>
        <el-table-column prop="current_approver" label="当前审批人" width="100" />
        <el-table-column prop="status_name" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ row.status_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="申请时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button v-if="row.status === 'pending'" type="warning" link @click="handleWithdraw(row)">
              撤回
            </el-button>
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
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

    <!-- 审批历史 -->
    <el-card v-if="activeTab === 'history'">
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="biz_type" label="类型" width="120" />
        <el-table-column prop="biz_id" label="关联单据" width="150" />
        <el-table-column prop="action_name" label="操作" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)" size="small">{{ row.action_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="comment" label="意见" min-width="200" show-overflow-tooltip />
        <el-table-column prop="create_time" label="审批时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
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

    <!-- 审批操作对话框 -->
    <el-dialog v-model="actionVisible" title="审批操作" width="500px">
      <el-form ref="actionFormRef" :model="actionForm" label-width="100px">
        <el-form-item label="操作">
          <el-radio-group v-model="actionForm.action">
            <el-radio label="approve">同意</el-radio>
            <el-radio label="reject">驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="意见">
          <el-input v-model="actionForm.comment" type="textarea" :rows="3" placeholder="输入审批意见" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="actionVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitAction">确认</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="审批详情" width="700px">
      <el-descriptions v-if="currentTask" :column="2" border>
        <el-descriptions-item label="申请类型">{{ currentTask.biz_type_name }}</el-descriptions-item>
        <el-descriptions-item label="关联单据">#{{ currentTask.biz_id }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ currentTask.applicant_name }}</el-descriptions-item>
        <el-descriptions-item label="当前步骤">第 {{ currentTask.step }} / {{ currentTask.total_steps }} 步</el-descriptions-item>
        <el-descriptions-item label="申请原因" :span="2">{{ currentTask.reason || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">审批记录</el-divider>
      <el-timeline v-if="currentTask?.records?.length">
        <el-timeline-item
          v-for="record in currentTask.records"
          :key="record.step"
          :type="getActionType(record.action)"
        >
          <p>
            <strong>{{ record.approver_name }}</strong>
            {{ record.action_name }}
          </p>
          <p v-if="record.comment" class="record-comment">{{ record.comment }}</p>
          <p class="record-time">{{ formatTime(record.create_time) }}</p>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无审批记录" />

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button
          v-if="activeTab === 'pending' && currentTask?.status === 'pending'"
          type="success"
          @click="handleApproveFromDetail"
        >
          同意
        </el-button>
        <el-button
          v-if="activeTab === 'pending' && currentTask?.status === 'pending'"
          type="danger"
          @click="handleRejectFromDetail"
        >
          驳回
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { approvalApi } from '@/api/approval'

const activeTab = ref('pending')
const loading = ref(false)
const tableData = ref([])
const pendingCount = ref(0)

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const actionVisible = ref(false)
const actionFormRef = ref(null)
const submitting = ref(false)
const actionForm = reactive({
  action: 'approve',
  comment: ''
})

const detailVisible = ref(false)
const currentTask = ref(null)

const getStatusType = (status) => {
  return { pending: 'warning', approved: 'success', rejected: 'danger', withdrawn: 'info' }[status] || 'info'
}

const getActionType = (action) => {
  return { approve: 'success', reject: 'danger', withdraw: 'info' }[action] || 'info'
}

const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.page, page_size: pagination.pageSize }
    let res

    if (activeTab.value === 'pending') {
      res = await approvalApi.myPending(params)
      pendingCount.value = res.pagination?.total || 0
    } else if (activeTab.value === 'submitted') {
      res = await approvalApi.mySubmitted(params)
    } else {
      res = await approvalApi.history(params)
    }

    tableData.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const handleTabChange = () => {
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

const handleView = async (row) => {
  try {
    const res = await approvalApi.taskDetail(row.id)
    currentTask.value = res
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

const handleViewBiz = (row) => {
  // 根据业务类型跳转到对应详情页
  const routes = {
    custom_demand: '/custom-demand/',
    purchase_order: '/purchase/order/',
    work_order_change: '/work-order/',
    debug_record: '/debug/'
  }
  const base = routes[row.biz_type] || '/'
  window.location.href = base + row.biz_id
}

const handleApprove = (row) => {
  currentTask.value = row
  actionForm.action = 'approve'
  actionForm.comment = ''
  actionVisible.value = true
}

const handleReject = (row) => {
  currentTask.value = row
  actionForm.action = 'reject'
  actionForm.comment = ''
  actionVisible.value = true
}

const handleApproveFromDetail = () => {
  actionForm.action = 'approve'
  actionForm.comment = ''
  handleApprove(currentTask.value)
}

const handleRejectFromDetail = () => {
  actionForm.action = 'reject'
  actionForm.comment = ''
  handleReject(currentTask.value)
}

const handleSubmitAction = async () => {
  submitting.value = true
  try {
    await approvalApi.action(currentTask.value.id, actionForm)
    ElMessage.success('操作成功')
    actionVisible.value = false
    detailVisible.value = false
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleWithdraw = async (row) => {
  try {
    await approvalApi.cancel(row.id)
    ElMessage.success('已撤回')
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '撤回失败')
  }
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

.record-comment {
  color: #606266;
  font-size: 13px;
  margin: 4px 0;
}

.record-time {
  color: #909399;
  font-size: 12px;
  margin: 4px 0 0;
}
</style>
