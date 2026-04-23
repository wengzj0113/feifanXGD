<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">通知中心</h2>
      <div class="header-actions">
        <el-button type="primary" link @click="handleMarkAllRead">
          <el-icon><Check /></el-icon>
          全部已读
        </el-button>
      </div>
    </div>

    <!-- 筛选 -->
    <el-card style="margin-bottom: 20px">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="类型">
          <el-select v-model="searchForm.type" placeholder="全部" clearable style="width: 120px">
            <el-option label="通知" value="info" />
            <el-option label="警告" value="warning" />
            <el-option label="错误" value="error" />
            <el-option label="成功" value="success" />
            <el-option label="系统" value="system" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_read" placeholder="全部" clearable style="width: 120px">
            <el-option label="未读" value="false" />
            <el-option label="已读" value="true" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 通知列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column type="selection" width="50" />
        <el-table-column label="类型" width="80">
          <template #default="{ row }">
            <el-icon :color="getTypeColor(row.type)" size="20">
              <component :is="getTypeIcon(row.type)" />
            </el-icon>
          </template>
        </el-table-column>
        <el-table-column label="通知内容" min-width="300">
          <template #default="{ row }">
            <div class="notification-content" :class="{ unread: !row.is_read }">
              <div class="notification-title">{{ row.title }}</div>
              <div class="notification-body" v-if="row.content">{{ row.content }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="优先级" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)" size="small">
              {{ row.priority_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="关联" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.reference_type" size="small" type="info">
              {{ row.reference_type }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-button
              v-if="!row.is_read"
              type="primary"
              link
              @click="handleMarkRead([row.id])"
            >
              标记已读
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Check, InfoFilled, WarningFilled, CircleCheckFilled, CircleCloseFilled, Bell } from '@element-plus/icons-vue'
import { notificationApi } from '@/api/notification'

const loading = ref(false)
const tableData = ref([])

const searchForm = reactive({
  type: '',
  is_read: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

let pollInterval = null

const getTypeColor = (type) => {
  return { info: '#409eff', warning: '#e6a23c', error: '#f56c6c', success: '#67c23a', system: '#909399' }[type] || '#909399'
}

const getTypeIcon = (type) => {
  return { info: InfoFilled, warning: WarningFilled, error: CircleCloseFilled, success: CircleCheckFilled, system: Bell }[type] || Bell
}

const getPriorityType = (priority) => {
  return { low: 'info', normal: '', medium: 'warning', high: 'danger', urgent: 'danger' }[priority] || 'info'
}

const formatTime = (time) => {
  if (!time) return '-'
  const d = new Date(time)
  const now = new Date()
  const diff = now - d

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return d.toLocaleDateString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.type) params.type = searchForm.type
    if (searchForm.is_read) params.is_read = searchForm.is_read

    const res = await notificationApi.list(params)
    tableData.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.type = ''
  searchForm.is_read = ''
  handleSearch()
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

const handleMarkRead = async (ids) => {
  try {
    await notificationApi.markRead(ids)
    ElMessage.success('已标记为已读')
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

const handleMarkAllRead = async () => {
  try {
    await notificationApi.markAllRead()
    ElMessage.success('全部已标记为已读')
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除这条通知？', '确认', { type: 'warning' })
    await notificationApi.delete(row.id)
    ElMessage.success('已删除')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}

onMounted(() => {
  fetchData()
  // 每30秒轮询
  pollInterval = setInterval(fetchData, 30000)
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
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

.notification-content {
  padding: 5px 0;
}

.notification-title {
  font-weight: 500;
  color: #303133;
}

.notification-content.unread .notification-title {
  font-weight: 600;
  color: #409eff;
}

.notification-body {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
