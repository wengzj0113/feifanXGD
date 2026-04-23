<template>
  <div class="page-container">
    <div class="page-header">
      <el-button @click="router.push('/bom')">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <h2 class="page-title">BOM详情</h2>
      <div class="header-actions">
        <el-button type="primary" v-if="!isEditing" @click="handleEdit">编辑</el-button>
        <el-button type="success" v-if="bomData.status === 0" @click="handleActivate">生效</el-button>
        <el-button type="warning" v-if="bomData.status === 1" @click="handleDeactivate">停用</el-button>
      </div>
    </div>

    <!-- 基本信息 -->
    <el-card class="info-card">
      <template #header>
        <div class="card-header">
          <span>基本信息</span>
        </div>
      </template>
      <el-descriptions :column="3" border v-if="!isEditing">
        <el-descriptions-item label="BOM编码">{{ bomData.bom_code }}</el-descriptions-item>
        <el-descriptions-item label="产品型号">{{ bomData.product_model || '-' }}</el-descriptions-item>
        <el-descriptions-item label="设备类型">{{ getDeviceTypeName(bomData.device_type) }}</el-descriptions-item>
        <el-descriptions-item label="版本">{{ bomData.version }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(bomData.status)">{{ getStatusName(bomData.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建人">{{ bomData.create_user_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDateTime(bomData.create_time) }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ bomData.remark || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-form v-else ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="产品型号" prop="productModel">
              <el-input v-model="formData.productModel" placeholder="请输入产品型号" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="设备类型" prop="deviceType">
              <el-select v-model="formData.deviceType" placeholder="请选择" style="width: 100%">
                <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="版本" prop="version">
              <el-input v-model="formData.version" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave">保存</el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 物料清单 -->
    <el-card class="items-card">
      <template #header>
        <div class="card-header">
          <span>物料清单</span>
          <el-button type="primary" size="small" v-if="bomData.status !== 1" @click="handleAddItem">
            <el-icon><Plus /></el-icon>
            添加物料
          </el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border style="width: 100%" row-key="id">
        <el-table-column prop="part_code" label="部件编号" width="150" />
        <el-table-column prop="part_name" label="部件名称" min-width="150" />
        <el-table-column prop="spec" label="规格" width="150" />
        <el-table-column prop="level" label="层级" width="80" align="center">
          <template #default="{ row }">
            <el-tag size="small">L{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="用量" width="100" align="center" />
        <el-table-column prop="unit" label="单位" width="80" align="center" />
        <el-table-column prop="is_optional" label="类型" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_optional === 1" type="info" size="small">可选</el-tag>
            <el-tag v-else type="success" size="small">必选</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column label="操作" width="120" fixed="right" v-if="bomData.status !== 1">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEditItem(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDeleteItem(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加/编辑物料对话框 -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="itemDialogTitle"
      width="600px"
      @close="handleItemDialogClose"
    >
      <el-form ref="itemFormRef" :model="itemFormData" :rules="itemFormRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="部件编号" prop="partCode">
              <el-input v-model="itemFormData.partCode" placeholder="请输入部件编号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="部件名称" prop="partName">
              <el-input v-model="itemFormData.partName" placeholder="请输入部件名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="规格">
              <el-input v-model="itemFormData.spec" placeholder="请输入规格" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="层级" prop="level">
              <el-select v-model="itemFormData.level" style="width: 100%">
                <el-option :value="1" label="L1 - 一级" />
                <el-option :value="2" label="L2 - 二级" />
                <el-option :value="3" label="L3 - 三级" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="用量" prop="quantity">
              <el-input-number v-model="itemFormData.quantity" :min="0.001" :precision="4" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单位">
              <el-select v-model="itemFormData.unit" style="width: 100%">
                <el-option value="PCS" label="PCS" />
                <el-option value="SET" label="SET" />
                <el-option value="KG" label="KG" />
                <el-option value="M" label="M" />
                <el-option value="L" label="L" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="是否可选">
              <el-switch v-model="itemFormData.isOptional" :active-value="1" :inactive-value="0" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="itemFormData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleItemSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import { bomApi } from '@/api/bom'
import { formatDateTime } from '@/utils'
import { DEVICE_TYPES } from '@/utils/const'

const route = useRoute()
const router = useRouter()

const BOM_STATUS = [
  { value: 0, label: '草稿' },
  { value: 1, label: '生效' },
  { value: 2, label: '停用' }
]

const getDeviceTypeName = (type) => {
  const item = DEVICE_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const getStatusName = (status) => {
  const item = BOM_STATUS.find(s => s.value === status)
  return item ? item.label : '未知'
}

const getStatusType = (status) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 2) return 'warning'
  return 'info'
}

const loading = ref(false)
const isEditing = ref(false)
const bomData = ref({})
const tableData = ref([])
const formRef = ref(null)
const formData = reactive({
  productModel: '',
  deviceType: '',
  version: '',
  remark: ''
})
const formRules = {
  deviceType: [{ required: true, message: '请选择设备类型', trigger: 'change' }]
}

const itemDialogVisible = ref(false)
const itemDialogTitle = ref('添加物料')
const itemFormRef = ref(null)
const editingItemId = ref(null)
const itemFormData = reactive({
  partCode: '',
  partName: '',
  spec: '',
  level: 1,
  quantity: 1,
  unit: 'PCS',
  isOptional: 0,
  remark: ''
})
const itemFormRules = {
  partCode: [{ required: true, message: '请输入部件编号', trigger: 'blur' }],
  partName: [{ required: true, message: '请输入部件名称', trigger: 'blur' }],
  level: [{ required: true, message: '请选择层级', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入用量', trigger: 'blur' }]
}

const fetchDetail = async () => {
  loading.value = true
  try {
    const res = await bomApi.detail(route.params.id)
    bomData.value = res
    tableData.value = res.items || []
    formData.productModel = res.product_model || ''
    formData.deviceType = res.device_type || ''
    formData.version = res.version || ''
    formData.remark = res.remark || ''
  } catch (error) {
    console.error('Fetch detail failed:', error)
  } finally {
    loading.value = false
  }
}

const handleEdit = () => {
  isEditing.value = true
}

const handleCancel = () => {
  isEditing.value = false
  fetchDetail()
}

const handleSave = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await bomApi.update(route.params.id, {
          product_model: formData.productModel,
          device_type: formData.deviceType,
          version: formData.version,
          remark: formData.remark
        })
        ElMessage.success('BOM已更新')
        isEditing.value = false
        fetchDetail()
      } catch (error) {
        console.error('Save failed:', error)
      }
    }
  })
}

const handleActivate = async () => {
  try {
    await bomApi.update(route.params.id, { status: 1 })
    ElMessage.success('BOM已生效')
    fetchDetail()
  } catch (error) {
    console.error('Activate failed:', error)
  }
}

const handleDeactivate = async () => {
  try {
    await bomApi.update(route.params.id, { status: 2 })
    ElMessage.success('BOM已停用')
    fetchDetail()
  } catch (error) {
    console.error('Deactivate failed:', error)
  }
}

const handleAddItem = () => {
  itemDialogTitle.value = '添加物料'
  editingItemId.value = null
  itemDialogVisible.value = true
}

const handleEditItem = (row) => {
  itemDialogTitle.value = '编辑物料'
  editingItemId.value = row.id
  itemFormData.partCode = row.part_code
  itemFormData.partName = row.part_name
  itemFormData.spec = row.spec || ''
  itemFormData.level = row.level
  itemFormData.quantity = row.quantity
  itemFormData.unit = row.unit
  itemFormData.isOptional = row.is_optional
  itemFormData.remark = row.remark || ''
  itemDialogVisible.value = true
}

const handleDeleteItem = async (row) => {
  try {
    await bomApi.deleteItem(row.id)
    ElMessage.success('物料已删除')
    fetchDetail()
  } catch (error) {
    console.error('Delete item failed:', error)
  }
}

const handleItemSubmit = async () => {
  if (!itemFormRef.value) return
  await itemFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (editingItemId.value) {
          await bomApi.updateItem(editingItemId.value, {
            part_code: itemFormData.partCode,
            part_name: itemFormData.partName,
            spec: itemFormData.spec,
            level: itemFormData.level,
            quantity: itemFormData.quantity,
            unit: itemFormData.unit,
            is_optional: itemFormData.isOptional,
            remark: itemFormData.remark
          })
          ElMessage.success('物料已更新')
        } else {
          await bomApi.addItem(route.params.id, {
            part_code: itemFormData.partCode,
            part_name: itemFormData.partName,
            spec: itemFormData.spec,
            level: itemFormData.level,
            quantity: itemFormData.quantity,
            unit: itemFormData.unit,
            is_optional: itemFormData.isOptional,
            remark: itemFormData.remark
          })
          ElMessage.success('物料已添加')
        }
        itemDialogVisible.value = false
        fetchDetail()
      } catch (error) {
        console.error('Submit item failed:', error)
      }
    }
  })
}

const handleItemDialogClose = () => {
  itemFormRef.value?.resetFields()
  itemFormData.partCode = ''
  itemFormData.partName = ''
  itemFormData.spec = ''
  itemFormData.level = 1
  itemFormData.quantity = 1
  itemFormData.unit = 'PCS'
  itemFormData.isOptional = 0
  itemFormData.remark = ''
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.page-title {
  flex: 1;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.info-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
