<template>
  <div class="page-container">
    <el-card class="form-card">
      <template #header>
        <span>新建采购订单</span>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        style="max-width: 900px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="供应商" prop="supplier_id">
              <el-select
                v-model="form.supplier_id"
                placeholder="请选择供应商"
                filterable
                style="width: 100%"
                @change="handleSupplierChange"
              >
                <el-option
                  v-for="supplier in suppliers"
                  :key="supplier.id"
                  :label="supplier.name"
                  :value="supplier.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="采购类型" prop="po_type">
              <el-select v-model="form.po_type" placeholder="请选择" style="width: 100%">
                <el-option label="部件采购" value="parts" />
                <el-option label="原材料" value="materials" />
                <el-option label="设备" value="equipment" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="联系人">
              <el-input v-model="form.contact" placeholder="输入联系人" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="输入联系电话" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="下单日期">
              <el-date-picker
                v-model="form.order_date"
                type="date"
                placeholder="选择日期"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="预计交货">
              <el-date-picker
                v-model="form.expected_date"
                type="date"
                placeholder="选择日期"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="收货地址">
          <el-input v-model="form.delivery_address" placeholder="输入收货地址" />
        </el-form-item>

        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="输入备注" />
        </el-form-item>

        <el-divider content-position="left">订单明细</el-divider>

        <!-- 明细表格 -->
        <div class="items-section">
          <div class="items-header">
            <el-button type="primary" size="small" @click="handleAddItem">
              <el-icon><Plus /></el-icon>
              添加物料
            </el-button>
          </div>

          <el-table :data="form.items" border size="small">
            <el-table-column label="序号" type="index" width="60" align="center" />
            <el-table-column label="部件编号" width="140">
              <template #default="{ row, $index }">
                <el-input v-model="row.part_code" placeholder="编号" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="部件名称" min-width="150">
              <template #default="{ row, $index }">
                <el-input v-model="row.part_name" placeholder="名称" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="规格" width="120">
              <template #default="{ row, $index }">
                <el-input v-model="row.spec" placeholder="规格" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="单位" width="70" align="center">
              <template #default="{ row, $index }">
                <el-input v-model="row.unit" placeholder="个" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="数量" width="90" align="center">
              <template #default="{ row, $index }">
                <el-input-number
                  v-model="row.quantity"
                  :min="1"
                  :max="9999"
                  size="small"
                  style="width: 80px"
                />
              </template>
            </el-table-column>
            <el-table-column label="单价" width="100" align="right">
              <template #default="{ row, $index }">
                <el-input-number
                  v-model="row.unit_price"
                  :min="0"
                  :precision="2"
                  size="small"
                  style="width: 90px"
                />
              </template>
            </el-table-column>
            <el-table-column label="小计" width="100" align="right">
              <template #default="{ row }">
                <strong>¥{{ ((row.quantity || 0) * (row.unit_price || 0)).toLocaleString() }}</strong>
              </template>
            </el-table-column>
            <el-table-column label="备注" width="120">
              <template #default="{ row, $index }">
                <el-input v-model="row.remark" placeholder="备注" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70" align="center">
              <template #default="{ $index }">
                <el-button type="danger" link size="small" @click="handleRemoveItem($index)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <div class="items-footer">
            <span class="total-label">合计金额：</span>
            <span class="total-amount">¥{{ totalAmount.toLocaleString() }}</span>
          </div>
        </div>

        <el-form-item style="margin-top: 20px">
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            创建订单
          </el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import purchaseApi from '@/api/purchase'

const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)
const suppliers = ref([])

const form = reactive({
  supplier_id: null,
  supplier_name: '',
  po_type: 'parts',
  order_date: '',
  expected_date: '',
  contact: '',
  phone: '',
  delivery_address: '',
  remark: '',
  items: []
})

const rules = {
  supplier_id: [
    { required: true, message: '请选择供应商', trigger: 'change' }
  ],
  po_type: [
    { required: true, message: '请选择采购类型', trigger: 'change' }
  ]
}

// 计算总金额
const totalAmount = computed(() => {
  return form.items.reduce((sum, item) => {
    return sum + (item.quantity || 0) * (item.unit_price || 0)
  }, 0)
})

// 加载供应商列表
const loadSuppliers = async () => {
  try {
    const res = await purchaseApi.supplierList({ page: 1, page_size: 100 })
    suppliers.value = res.list || []
  } catch (error) {
    console.error('Load suppliers failed:', error)
  }
}

// 选择供应商时自动填充联系信息
const handleSupplierChange = (supplierId) => {
  const supplier = suppliers.value.find(s => s.id === supplierId)
  if (supplier) {
    form.supplier_name = supplier.name
    if (!form.contact && supplier.contact) {
      form.contact = supplier.contact
    }
    if (!form.phone && supplier.phone) {
      form.phone = supplier.phone
    }
  }
}

// 添加物料行
const handleAddItem = () => {
  form.items.push({
    part_id: null,
    part_code: '',
    part_name: '',
    spec: '',
    unit: '个',
    quantity: 1,
    unit_price: 0,
    subtotal: 0,
    remark: ''
  })
}

// 删除物料行
const handleRemoveItem = (index) => {
  form.items.splice(index, 1)
}

// 提交表单
const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  if (form.items.length === 0) {
    ElMessage.warning('请至少添加一个物料明细')
    return
  }

  // 验证每个物料
  const invalidItem = form.items.find(item => !item.part_name || item.quantity <= 0)
  if (invalidItem) {
    ElMessage.warning('请完善物料明细信息')
    return
  }

  submitting.value = true
  try {
    const data = {
      supplier_id: form.supplier_id,
      supplier_name: form.supplier_name,
      po_type: form.po_type,
      order_date: form.order_date,
      expected_date: form.expected_date,
      contact: form.contact,
      phone: form.phone,
      delivery_address: form.delivery_address,
      remark: form.remark,
      items: form.items.map(item => ({
        part_id: item.part_id,
        part_code: item.part_code,
        part_name: item.part_name,
        spec: item.spec,
        unit: item.unit,
        quantity: item.quantity,
        unit_price: item.unit_price,
        remark: item.remark
      }))
    }

    await purchaseApi.createOrder(data)
    ElMessage.success('采购订单创建成功')
    router.push('/purchase/order')
  } catch (error) {
    console.error('Submit failed:', error)
    ElMessage.error(error.message || '创建失败')
  } finally {
    submitting.value = false
  }
}

// 取消
const handleCancel = () => {
  router.back()
}

onMounted(() => {
  loadSuppliers()
  // 初始化一行空的物料
  handleAddItem()
})
</script>

<style scoped>
.form-card {
  margin-bottom: 20px;
}

.items-section {
  margin-bottom: 20px;
}

.items-header {
  margin-bottom: 10px;
}

.items-footer {
  margin-top: 15px;
  text-align: right;
  padding: 10px 0;
  border-top: 1px solid #eee;
}

.total-label {
  font-size: 16px;
  color: #606266;
  margin-right: 10px;
}

.total-amount {
  font-size: 24px;
  font-weight: 600;
  color: #f56c6c;
}
</style>
