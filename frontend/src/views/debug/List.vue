<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">调试记录</h2>
    </div>

    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="device_serial" label="设备序列号" width="150" />
        <el-table-column prop="wo_id" label="工单ID" width="100" />
        <el-table-column prop="debug_type_name" label="调试类型" width="100" />
        <el-table-column prop="debug_time" label="调试时间" width="180" />
        <el-table-column prop="debug_result_name" label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="getDebugResultType(row.debug_result)">
              {{ row.debug_result_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_problem" label="问题描述" />
        <el-table-column label="操作" fixed="right" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { debugApi } from '@/api/debug'
import { useDictStore } from '@/stores/dict'

const dictStore = useDictStore()

const loading = ref(false)
const tableData = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const getDebugResultType = (result) => dictStore.getDebugResultType(result)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await debugApi.list({
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list
    pagination.total = res.pagination.total
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

const handleDetail = (row) => {
  // TODO: Navigate to detail page
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>
