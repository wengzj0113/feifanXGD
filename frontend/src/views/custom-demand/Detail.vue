<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">需求详情</h2>
      <el-button @click="handleBack">返回</el-button>
    </div>

    <el-card v-loading="loading">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="需求编号">
          {{ detail.demand_code }}
        </el-descriptions-item>
        <el-descriptions-item label="客户名称">
          {{ detail.customer_name }}
        </el-descriptions-item>
        <el-descriptions-item label="设备类型">
          {{ getDeviceTypeName(detail.device_type) }}
        </el-descriptions-item>
        <el-descriptions-item label="交付时间">
          {{ detail.delivery_time }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(detail.status)">
            {{ getStatusName(detail.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建人">
          {{ detail.create_user_name }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(detail.create_time) }}
        </el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <h3>非标参数</h3>
      <pre v-if="detail.spec_param" class="json-view">{{ JSON.stringify(detail.spec_param, null, 2) }}</pre>
      <el-empty v-else description="暂无" :image-size="60" />

      <h3>设计要求</h3>
      <p class="text-content">{{ detail.design_require || '暂无' }}</p>

      <el-divider />

      <h3>关联工单</h3>
      <el-table :data="detail.work_orders" v-if="detail.work_orders?.length">
        <el-table-column prop="wo_code" label="工单编号" />
        <el-table-column prop="device_serial" label="设备序列号" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag>{{ getWorkOrderStatusName(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewWorkOrder(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="暂无关联工单" :image-size="60" />
    </el-card>

    <!-- 操作按钮 -->
    <el-card v-if="detail.status !== undefined && detail.status < 2" class="action-card">
      <el-button
        v-if="detail.status === 0"
        type="primary"
        @click="handleUpdateStatus(1)"
      >
        标记为设计完成
      </el-button>
      <el-button
        v-if="detail.status === 1"
        type="success"
        @click="handleUpdateStatus(2)"
      >
        下单
      </el-button>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { customDemandApi } from '@/api/customDemand'
import { useDictStore } from '@/stores/dict'
import { formatDateTime } from '@/utils'

const route = useRoute()
const router = useRouter()
const dictStore = useDictStore()

const loading = ref(false)
const detail = ref({})

const getDeviceTypeName = (type) => dictStore.getDeviceTypeName(type)
const getStatusName = (status) => dictStore.getWorkOrderStatusName(status)
const getStatusType = (status) => dictStore.getWorkOrderStatusType(status)
const getWorkOrderStatusName = (status) => dictStore.getWorkOrderStatusName(status)

const fetchDetail = async () => {
  loading.value = true
  try {
    detail.value = await customDemandApi.detail(route.params.id)
  } catch (error) {
    console.error('Fetch detail failed:', error)
  } finally {
    loading.value = false
  }
}

const handleUpdateStatus = async (status) => {
  try {
    await customDemandApi.updateStatus({ id: detail.value.id, status })
    ElMessage.success('状态更新成功')
    fetchDetail()
  } catch (error) {
    console.error('Update status failed:', error)
  }
}

const handleBack = () => {
  router.back()
}

const viewWorkOrder = (row) => {
  router.push(`/work-order/${row.id}`)
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.json-view {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
  font-size: 13px;
  overflow-x: auto;
}

.text-content {
  color: #666;
  line-height: 1.6;
}

.action-card {
  margin-top: 20px;
}
</style>
