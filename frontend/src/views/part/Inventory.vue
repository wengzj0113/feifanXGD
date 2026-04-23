<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">库存管理</h2>
    </div>

    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="part_code" label="部件编号" width="150" />
        <el-table-column prop="part_name" label="部件名称" width="150" />
        <el-table-column prop="spec" label="规格" />
        <el-table-column prop="stock_qty" label="库存数量" width="100" />
        <el-table-column prop="safe_stock" label="安全库存" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.stock_qty <= row.safe_stock ? 'danger' : 'success'">
              {{ row.stock_qty <= row.safe_stock ? '库存不足' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { partApi } from '@/api/part'

const loading = ref(false)
const tableData = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res = await partApi.inventoryList({ page_size: 100 })
    tableData.value = res.list
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>
