<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">部件管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新增部件
      </el-button>
      <el-button type="success" @click="router.push('/print-label/part')">
        <el-icon><Printer /></el-icon>
        标签打印
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="部件名称">
          <el-input v-model="searchForm.partName" placeholder="请输入部件名称" clearable />
        </el-form-item>
        <el-form-item label="部件类型">
          <el-select v-model="searchForm.partType" placeholder="请选择" clearable>
            <el-option v-for="item in PART_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表区域 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="part_code" label="部件编号" width="150" />
        <el-table-column prop="part_name" label="部件名称" width="150" />
        <el-table-column prop="part_type" label="部件类型" width="100">
          <template #default="{ row }">
            {{ getPartTypeName(row.part_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="spec" label="规格" />
        <el-table-column prop="stock_qty" label="库存数量" width="100">
          <template #default="{ row }">
            <span :class="{ 'low-stock': row.stock_qty <= row.safe_stock }">
              {{ row.stock_qty }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="safe_stock" label="安全库存" width="100" />
        <el-table-column prop="supplier" label="供应商" width="120" />
        <el-table-column label="操作" fixed="right" width="120">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleInventory(row)">库存</el-button>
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

    <!-- 库存操作对话框 -->
    <el-dialog v-model="inventoryDialogVisible" title="库存操作" width="400px">
      <el-form :model="inventoryForm" label-width="100px">
        <el-form-item label="部件名称">
          {{ inventoryForm.part_name }}
        </el-form-item>
        <el-form-item label="当前库存">
          {{ inventoryForm.current_stock }}
        </el-form-item>
        <el-form-item label="操作类型">
          <el-radio-group v-model="inventoryForm.type">
            <el-radio label="in">入库</el-radio>
            <el-radio label="out">出库</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="inventoryForm.quantity" :min="1" />
        </el-form-item>
        <el-form-item label="仓库">
          <el-input v-model="inventoryForm.warehouse" placeholder="请输入仓库位置" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="inventoryDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleInventorySubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Printer } from '@element-plus/icons-vue'
import { partApi } from '@/api/part'
import { useDictStore } from '@/stores/dict'
import { PART_TYPES } from '@/utils/const'

const router = useRouter()

const dictStore = useDictStore()

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  partName: '',
  partType: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const inventoryDialogVisible = ref(false)
const inventoryForm = reactive({
  id: null,
  part_name: '',
  current_stock: 0,
  type: 'in',
  quantity: 1,
  warehouse: ''
})

const getPartTypeName = (type) => dictStore.getPartTypeName(type)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await partApi.list({
      part_name: searchForm.partName || undefined,
      part_type: searchForm.partType || undefined,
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

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.partName = ''
  searchForm.partType = ''
  handleSearch()
}

const handleCreate = () => {
  router.push('/part/create')
}

const handleInventory = (row) => {
  inventoryForm.id = row.id
  inventoryForm.part_name = row.part_name
  inventoryForm.current_stock = row.stock_qty
  inventoryForm.type = 'in'
  inventoryForm.quantity = 1
  inventoryForm.warehouse = ''
  inventoryDialogVisible.value = true
}

const handleInventorySubmit = async () => {
  try {
    if (inventoryForm.type === 'in') {
      await partApi.inventoryIn({
        part_id: inventoryForm.id,
        quantity: inventoryForm.quantity,
        warehouse: inventoryForm.warehouse
      })
    } else {
      await partApi.inventoryOut({
        part_id: inventoryForm.id,
        quantity: inventoryForm.quantity,
        warehouse: inventoryForm.warehouse
      })
    }
    ElMessage.success('操作成功')
    inventoryDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Inventory operation failed:', error)
  }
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

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.low-stock {
  color: #f56c6c;
  font-weight: bold;
}
</style>
