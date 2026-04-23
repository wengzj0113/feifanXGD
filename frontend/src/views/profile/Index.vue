<template>
  <div class="profile-container">
    <!-- ========== 左侧：个人信息卡 ========== -->
    <div class="profile-sidebar">
      <div class="user-card">
        <!-- 头像 -->
        <div class="avatar" :style="{ background: avatarColor }">
          {{ realNameInitial }}
        </div>
        <div class="user-info">
          <h3>{{ userInfo?.real_name || '未知用户' }}</h3>
          <p class="username">@{{ userInfo?.username }}</p>
          <el-tag size="small" type="primary">{{ userInfo?.role_name || '普通用户' }}</el-tag>
        </div>
        <el-divider style="margin: 16px 0" />
        <div class="info-list">
          <div class="info-item">
            <el-icon><OfficeBuilding /></el-icon>
            <span>{{ userInfo?.department || '-' }}</span>
          </div>
          <div class="info-item">
            <el-icon><Message /></el-icon>
            <span>{{ userInfo?.phone || '-' }}</span>
          </div>
          <div class="info-item">
            <el-icon><MessageBox /></el-icon>
            <span>{{ userInfo?.email || '-' }}</span>
          </div>
        </div>
        <el-divider style="margin: 16px 0" />
        <el-button type="primary" plain style="width: 100%" @click="showChangePwd = true">
          <el-icon><Lock /></el-icon>
          修改密码
        </el-button>
      </div>
    </div>

    <!-- ========== 右侧：内容区 ========== -->
    <div class="profile-main">
      <el-tabs v-model="activeTab" class="profile-tabs">
        <!-- ===== Tab1：今日概况 ===== -->
        <el-tab-pane label="今日概况" name="summary">
          <div class="stat-cards">
            <div class="stat-card stat-primary" @click="goTab('records')">
              <div class="stat-value">{{ summary.total_count || 0 }}</div>
              <div class="stat-label">今日报工</div>
            </div>
            <div class="stat-card stat-success">
              <div class="stat-value">{{ summary.total_good_qty || 0 }}</div>
              <div class="stat-label">良品数量</div>
            </div>
            <div class="stat-card stat-danger">
              <div class="stat-value">{{ summary.total_bad_qty || 0 }}</div>
              <div class="stat-label">不良数量</div>
            </div>
            <div class="stat-card stat-warning">
              <div class="stat-value">{{ todoCount }}</div>
              <div class="stat-label">待办工序</div>
            </div>
          </div>
          <el-divider content-position="left">今日报工详情</el-divider>
          <el-row :gutter="16" v-if="Object.keys(summary.by_type || {}).length">
            <el-col :span="8" v-for="(item, key) in summary.by_type" :key="key">
              <el-card shadow="hover" class="type-card">
                <div class="type-name">{{ key }}</div>
                <div class="type-stats">
                  <span>次数: <strong>{{ item.count }}</strong></span>
                  <span>良品: <strong>{{ item.good_qty }}</strong></span>
                  <span>不良: <strong>{{ item.bad_qty }}</strong></span>
                </div>
              </el-card>
            </el-col>
          </el-row>
          <el-empty v-else description="今日暂无报工记录" :image-size="60" />
        </el-tab-pane>

        <!-- ===== Tab2：我的在产工单 ===== -->
        <el-tab-pane label="我的在产工单" name="orders">
          <el-table :data="orderList" v-loading="orderLoading" style="width: 100%">
            <el-table-column prop="wo_code" label="工单号" width="150" />
            <el-table-column prop="device_type" label="设备类型" width="130">
              <template #default="{ row }">{{ getDeviceTypeName(row.device_type) }}</template>
            </el-table-column>
            <el-table-column prop="product_model" label="产品型号" min-width="120" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">
                  {{ getStatusName(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="grab_time" label="接单时间" width="170">
              <template #default="{ row }">{{ formatDate(row.grab_time) }}</template>
            </el-table-column>
            <el-table-column label="操作" fixed="right" width="100">
              <template #default="{ row }">
                <el-button type="primary" link @click="goOrderDetail(row.id)">详情</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-model:current-page="orderPage"
            v-model:page-size="orderPageSize"
            :total="orderTotal"
            :page-sizes="[10, 20, 50]"
            layout="total, prev, pager, next"
            @current-change="loadOrders"
            style="margin-top: 16px; justify-content: flex-end"
          />
        </el-tab-pane>

        <!-- ===== Tab3：报工记录 ===== -->
        <el-tab-pane label="报工记录" name="records">
          <el-form :inline="true" :model="recordFilter" style="margin-bottom: 12px">
            <el-form-item label="日期范围">
              <el-date-picker
                v-model="recordFilter.dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                style="width: 240px"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadRecords">查询</el-button>
              <el-button @click="recordFilter.dateRange = null; loadRecords()">重置</el-button>
            </el-form-item>
          </el-form>
          <el-table :data="recordList" v-loading="recordLoading" style="width: 100%">
            <el-table-column prop="report_time" label="报工时间" width="170">
              <template #default="{ row }">{{ formatDate(row.report_time) }}</template>
            </el-table-column>
            <el-table-column prop="wo_code" label="工单号" width="150" />
            <el-table-column prop="device_serial" label="设备编号" width="130" />
            <el-table-column prop="process_name" label="工序" width="130" />
            <el-table-column prop="report_type" label="报工类型" width="100">
              <template #default="{ row }">{{ reportTypeMap[row.report_type] || row.report_type }}</template>
            </el-table-column>
            <el-table-column prop="good_qty" label="良品数" width="90" align="center" />
            <el-table-column prop="bad_qty" label="不良数" width="90" align="center" />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 2 ? 'success' : 'info'">
                  {{ row.status === 2 ? '已完成' : '进行中' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-model:current-page="recordPage"
            v-model:page-size="recordPageSize"
            :total="recordTotal"
            :page-sizes="[10, 20, 50]"
            layout="total, prev, pager, next"
            @current-change="loadRecords"
            style="margin-top: 16px; justify-content: flex-end"
          />
        </el-tab-pane>

        <!-- ===== Tab4：我的通知 ===== -->
        <el-tab-pane label="我的通知" name="notifications">
          <div style="margin-bottom: 12px; display: flex; gap: 8px; align-items: center">
            <el-radio-group v-model="notifFilter" size="small">
              <el-radio-button label="">全部</el-radio-button>
              <el-radio-button label="0">未读</el-radio-button>
              <el-radio-button label="1">已读</el-radio-button>
            </el-radio-group>
            <el-button size="small" @click="markAllRead" :disabled="notifUnreadCount === 0">
              全部标为已读
            </el-button>
          </div>
          <div class="notif-list">
            <div
              v-for="item in notifList"
              :key="item.id"
              class="notif-item"
              :class="{ unread: !item.is_read }"
              @click="handleNotifClick(item)"
            >
              <div class="notif-icon" :style="{ color: notifColor(item.type) }">
                <el-icon size="20"><Bell /></el-icon>
              </div>
              <div class="notif-body">
                <div class="notif-title">{{ item.title }}</div>
                <div class="notif-content">{{ item.content }}</div>
                <div class="notif-time">{{ formatDate(item.create_time) }}</div>
              </div>
              <div class="notif-action">
                <el-badge :is-dot="!item.is_read" />
              </div>
            </div>
            <el-empty v-if="!notifList.length" description="暂无通知" :image-size="60" />
          </div>
          <el-pagination
            v-model:current-page="notifPage"
            v-model:page-size="notifPageSize"
            :total="notifTotal"
            :page-sizes="[10, 20]"
            layout="total, prev, pager, next"
            @current-change="loadNotifications"
            style="margin-top: 16px; justify-content: flex-end"
          />
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- ========== 修改密码对话框 ========== -->
    <el-dialog v-model="showChangePwd" title="修改密码" width="400px">
      <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-width="90px">
        <el-form-item label="原密码" prop="oldPassword">
          <el-input v-model="pwdForm.oldPassword" type="password" show-password placeholder="请输入原密码" />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="pwdForm.newPassword" type="password" show-password placeholder="请输入新密码（至少6位）" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="pwdForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showChangePwd = false">取消</el-button>
        <el-button type="primary" :loading="pwdLoading" @click="handleChangePwd">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell, Lock, OfficeBuilding, Message, MessageBox } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
const authStore = useAuthStore()
const userInfo = computed(() => authStore.userInfo)
import { profileApi } from '@/api/profile'
import { notificationApi } from '@/api/notification'
import { formatDateTime } from '@/utils'
import { DEVICE_TYPES } from '@/utils/const'

const router = useRouter()

// 头像
const AVATAR_COLORS = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399', '#8E71d8', '#13c2c2']
const avatarColor = computed(() => {
  const name = userInfo.value?.real_name || 'U'
  const idx = name.charCodeAt(0) % AVATAR_COLORS.length
  return AVATAR_COLORS[idx]
})
const realNameInitial = computed(() => (userInfo.value?.real_name || 'U').charAt(0).toUpperCase())

const getDeviceTypeName = (type) => {
  const item = DEVICE_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const getStatusName = (status) => {
  const map = { 0:'待设计',1:'设计完成',2:'已下发',3:'采购中',4:'组装中',5:'调试中',6:'调试合格',7:'出厂',8:'已交付' }
  return map[status] ?? status
}
const getStatusType = (status) => {
  const map = { 0:'info',2:'warning',4:'primary',6:'success',8:'success' }
  return map[status] || 'info'
}

const formatDate = (v) => {
  if (!v) return '-'
  try { return formatDateTime(v) } catch { return v }
}

// ===== Tab 控制 =====
const activeTab = ref('summary')

// ===== 今日概况 =====
const summary = ref({})
const todoCount = ref(0)

const loadSummary = async () => {
  try {
    const res = await profileApi.todaySummary()
    summary.value = res
  } catch { summary.value = {} }
}

const loadTodoCount = async () => {
  try {
    const res = await profileApi.myTodo({ page_size: 1 })
    todoCount.value = res.pagination?.total || 0
  } catch { todoCount.value = 0 }
}

const goTab = (tab) => { activeTab.value = tab }

// ===== 我的在产工单 =====
const orderList = ref([])
const orderLoading = ref(false)
const orderPage = ref(1)
const orderPageSize = ref(10)
const orderTotal = ref(0)

const loadOrders = async () => {
  orderLoading.value = true
  try {
    const res = await profileApi.myOrders({
      grab_user_id: userInfo.value?.id,
      page: orderPage.value,
      page_size: orderPageSize.value,
    })
    orderList.value = res.list || []
    orderTotal.value = res.pagination?.total || 0
  } catch {
    orderList.value = []
  } finally {
    orderLoading.value = false
  }
}

const goOrderDetail = (id) => router.push(`/work-order/${id}`)

// ===== 报工记录 =====
const reportTypeMap = { 1:'开工', 2:'完工', 3:'不良', 4:'调试记录' }
const recordList = ref([])
const recordLoading = ref(false)
const recordPage = ref(1)
const recordPageSize = ref(10)
const recordTotal = ref(0)
const recordFilter = reactive({ dateRange: null })

const loadRecords = async () => {
  recordLoading.value = true
  try {
    const params = {
      page: recordPage.value,
      page_size: recordPageSize.value,
    }
    if (recordFilter.dateRange) {
      params.start_date = recordFilter.dateRange[0]
      params.end_date = recordFilter.dateRange[1]
    }
    const res = await profileApi.myRecords(params)
    recordList.value = res.list || []
    recordTotal.value = res.pagination?.total || 0
  } catch {
    recordList.value = []
  } finally {
    recordLoading.value = false
  }
}

// ===== 我的通知 =====
const notifList = ref([])
const notifLoading = ref(false)
const notifPage = ref(1)
const notifPageSize = ref(10)
const notifTotal = ref(0)
const notifUnreadCount = ref(0)
const notifFilter = ref('')

const notifColor = (type) => {
  const map = { info:'#409EFF', warning:'#E6A23C', error:'#F56C6C', success:'#67C23A', system:'#909399' }
  return map[type] || '#909399'
}

const loadNotifications = async () => {
  notifLoading.value = true
  try {
    const params = { page: notifPage.value, page_size: notifPageSize.value }
    if (notifFilter.value !== '') {
      params.is_read = notifFilter.value
    }
    const [notifRes, countRes] = await Promise.all([
      profileApi.myNotifications(params),
      notificationApi.unreadCount(),
    ])
    notifList.value = notifRes.list || []
    notifTotal.value = notifRes.pagination?.total || 0
    notifUnreadCount.value = countRes?.count || 0
  } catch {
    notifList.value = []
  } finally {
    notifLoading.value = false
  }
}

const handleNotifClick = async (item) => {
  if (!item.is_read) {
    await notificationApi.markRead(item.id).catch(() => {})
    item.is_read = true
    notifUnreadCount.value = Math.max(0, notifUnreadCount.value - 1)
  }
}

const markAllRead = async () => {
  await notificationApi.markAllRead().catch(() => {})
  ElMessage.success('已全部标为已读')
  loadNotifications()
}

// ===== 修改密码 =====
const showChangePwd = ref(false)
const pwdLoading = ref(false)
const pwdFormRef = ref(null)
const pwdForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

const validateConfirm = (_rule, value, callback) => {
  if (value !== pwdForm.newPassword) callback(new Error('两次密码不一致'))
  else callback()
}
const pwdRules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ],
}

const handleChangePwd = async () => {
  const valid = await pwdFormRef.value?.validate().catch(() => false)
  if (!valid) return
  pwdLoading.value = true
  try {
    await profileApi.changePassword({
      old_password: pwdForm.oldPassword,
      new_password: pwdForm.newPassword,
    })
    ElMessage.success('密码修改成功')
    showChangePwd.value = false
    pwdForm.oldPassword = ''
    pwdForm.newPassword = ''
    pwdForm.confirmPassword = ''
  } catch (e) {
    ElMessage.error(e.message || '修改失败')
  } finally {
    pwdLoading.value = false
  }
}

// ===== 初始化 =====
onMounted(() => {
  if (!userInfo.value) authStore.getUserInfo()
  loadSummary()
  loadTodoCount()
  loadOrders()
  loadRecords()
  loadNotifications()
})
</script>

<style scoped>
.profile-container {
  display: flex;
  gap: 20px;
  padding: 20px;
  height: 100%;
  overflow: hidden;
}

/* === 左侧个人信息卡 === */
.profile-sidebar {
  width: 260px;
  flex-shrink: 0;
}
.user-card {
  background: #fff;
  border-radius: 8px;
  padding: 24px 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  text-align: center;
}
.avatar {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  font-weight: bold;
  color: #fff;
  margin: 0 auto 12px;
}
.user-info h3 {
  margin: 0 0 4px;
  font-size: 18px;
}
.username {
  margin: 0 0 8px;
  color: #909399;
  font-size: 13px;
}
.info-list {
  text-align: left;
}
.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
  font-size: 13px;
  color: #606266;
}
.info-item .el-icon {
  color: #909399;
  flex-shrink: 0;
}

/* === 右侧主内容 === */
.profile-main {
  flex: 1;
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  overflow-y: auto;
}

/* === 统计卡片 === */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}
.stat-card {
  border-radius: 8px;
  padding: 20px 16px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.stat-primary { background: linear-gradient(135deg, #409EFF, #66b1ff); color: #fff; }
.stat-success { background: linear-gradient(135deg, #67C23A, #85ce61); color: #fff; }
.stat-danger  { background: linear-gradient(135deg, #F56C6C, #f78989); color: #fff; }
.stat-warning { background: linear-gradient(135deg, #E6A23C, #ebb563); color: #fff; }
.stat-value { font-size: 32px; font-weight: bold; line-height: 1.2; }
.stat-label { font-size: 13px; margin-top: 4px; opacity: 0.9; }

/* === 类型卡片 === */
.type-card { margin-bottom: 12px; }
.type-name { font-weight: 600; margin-bottom: 8px; color: #303133; }
.type-stats { display: flex; gap: 16px; font-size: 13px; color: #606266; }
.type-stats strong { color: #409EFF; }

/* === 通知列表 === */
.notif-list { }
.notif-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background 0.15s;
}
.notif-item:hover { background: #f9f9f9; }
.notif-item.unread { background: #ecf5ff; }
.notif-item.unread:hover { background: #d9ecff; }
.notif-icon { padding-top: 2px; }
.notif-body { flex: 1; }
.notif-title { font-weight: 600; font-size: 14px; margin-bottom: 4px; }
.notif-content { font-size: 13px; color: #606266; margin-bottom: 4px; }
.notif-time { font-size: 12px; color: #909399; }
.notif-action { padding-top: 6px; }
</style>
