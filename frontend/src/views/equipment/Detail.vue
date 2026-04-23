<template>
  <div class="page-container">
    <div class="page-header">
      <el-button @click="router.push('/equipment')">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <h2 class="page-title">设备详情</h2>
    </div>

    <!-- 基本信息 -->
    <el-card class="info-card">
      <template #header>
        <div class="card-header">
          <span>基本信息</span>
          <el-button type="primary" size="small" @click="handleEdit">编辑</el-button>
        </div>
      </template>

      <el-descriptions :column="3" border v-if="!isEditing">
        <el-descriptions-item label="设备编码">{{ equipmentData.equipment_code }}</el-descriptions-item>
        <el-descriptions-item label="设备名称">{{ equipmentData.equipment_name }}</el-descriptions-item>
        <el-descriptions-item label="设备类型">{{ getTypeName(equipmentData.equipment_type) }}</el-descriptions-item>
        <el-descriptions-item label="型号">{{ equipmentData.model || '-' }}</el-descriptions-item>
        <el-descriptions-item label="制造商">{{ equipmentData.manufacturer || '-' }}</el-descriptions-item>
        <el-descriptions-item label="序列号">{{ equipmentData.serial_no || '-' }}</el-descriptions-item>
        <el-descriptions-item label="安装位置">{{ equipmentData.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(equipmentData.status)">{{ getStatusName(equipmentData.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="采购日期">{{ equipmentData.purchase_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="保修截止">{{ equipmentData.warranty_end || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建人">{{ equipmentData.create_user_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ equipmentData.create_time || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ equipmentData.remark || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-form v-else ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备名称" prop="equipmentName">
              <el-input v-model="formData.equipmentName" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备类型" prop="equipmentType">
              <el-select v-model="formData.equipmentType" style="width: 100%">
                <el-option v-for="item in EQUIPMENT_TYPES" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="型号">
              <el-input v-model="formData.model" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="制造商">
              <el-input v-model="formData.manufacturer" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="序列号">
              <el-input v-model="formData.serialNo" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="安装位置">
              <el-input v-model="formData.location" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="采购日期">
              <el-date-picker v-model="formData.purchaseDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="保修截止">
              <el-date-picker v-model="formData.warrantyEnd" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="formData.status" style="width: 100%">
                <el-option v-for="item in EQUIPMENT_STATUS" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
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

    <!-- 点检记录 -->
    <el-card class="records-card">
      <template #header>
        <div class="card-header">
          <span>点检记录</span>
          <el-button type="primary" size="small" @click="showCheckDialog">提交点检</el-button>
        </div>
      </template>
      <el-table :data="checkRecords" v-loading="checkLoading" style="width: 100%">
        <el-table-column prop="check_time" label="点检时间" width="180" />
        <el-table-column prop="check_type_name" label="点检类型" width="100" />
        <el-table-column prop="check_item" label="点检项目" min-width="150" />
        <el-table-column prop="result_name" label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="row.result === 1 ? 'success' : row.result === 2 ? 'danger' : 'info'" size="small">
              {{ row.result_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="check_value" label="点检值" width="120" />
        <el-table-column prop="checker_name" label="点检人" width="100" />
      </el-table>
    </el-card>

    <!-- 保养记录 -->
    <el-card class="records-card">
      <template #header>
        <div class="card-header">
          <span>保养记录</span>
          <el-button type="primary" size="small" @click="showMaintenanceDialog">提交保养</el-button>
        </div>
      </template>
      <el-table :data="maintenanceRecords" v-loading="maintenanceLoading" style="width: 100%">
        <el-table-column prop="plan_date" label="计划日期" width="120" />
        <el-table-column prop="actual_date" label="实际日期" width="120" />
        <el-table-column prop="maintenance_type" label="保养类型" width="120" />
        <el-table-column prop="maintenance_item" label="保养项目" min-width="150" />
        <el-table-column prop="status_name" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : row.status === 2 ? 'warning' : 'info'" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="cost" label="费用" width="100" align="right" />
        <el-table-column prop="maintainer_name" label="保养人" width="100" />
      </el-table>
    </el-card>

    <!-- 点检对话框 -->
    <el-dialog v-model="checkDialogVisible" title="提交点检" width="500px">
      <el-form ref="checkFormRef" :model="checkFormData" label-width="100px">
        <el-form-item label="点检类型">
          <el-select v-model="checkFormData.checkType" style="width: 100%">
            <el-option value="daily" label="日点检" />
            <el-option value="weekly" label="周点检" />
            <el-option value="monthly" label="月点检" />
          </el-select>
        </el-form-item>
        <el-form-item label="点检项目">
          <el-input v-model="checkFormData.checkItem" placeholder="请输入点检项目" />
        </el-form-item>
        <el-form-item label="点检标准">
          <el-input v-model="checkFormData.checkStandard" type="textarea" :rows="2" placeholder="请输入点检标准" />
        </el-form-item>
        <el-form-item label="点检结果">
          <el-radio-group v-model="checkFormData.result">
            <el-radio :label="1">合格</el-radio>
            <el-radio :label="2">不合格</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="点检值">
          <el-input v-model="checkFormData.checkValue" placeholder="请输入实际点检值" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="checkFormData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="checkDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitCheck">确定</el-button>
      </template>
    </el-dialog>

    <!-- 保养对话框 -->
    <el-dialog v-model="maintenanceDialogVisible" title="提交保养" width="500px">
      <el-form ref="maintenanceFormRef" :model="maintenanceFormData" label-width="100px">
        <el-form-item label="保养类型">
          <el-select v-model="maintenanceFormData.maintenanceType" style="width: 100%">
            <el-option value="日常保养" label="日常保养" />
            <el-option value="一级保养" label="一级保养" />
            <el-option value="二级保养" label="二级保养" />
          </el-select>
        </el-form-item>
        <el-form-item label="计划日期">
          <el-date-picker v-model="maintenanceFormData.planDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="保养项目">
          <el-input v-model="maintenanceFormData.maintenanceItem" type="textarea" :rows="3" placeholder="请输入保养项目" />
        </el-form-item>
        <el-form-item label="保养结果">
          <el-input v-model="maintenanceFormData.maintenanceResult" type="textarea" :rows="2" placeholder="请输入保养结果" />
        </el-form-item>
        <el-form-item label="保养费用">
          <el-input-number v-model="maintenanceFormData.cost" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="maintenanceFormData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="maintenanceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitMaintenance">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { equipmentApi } from '@/api/equipment'

const route = useRoute()
const router = useRouter()

const EQUIPMENT_TYPES = [
  { value: 'production', label: '生产设备' },
  { value: 'test', label: '测试设备' },
  { value: 'packaging', label: '包装设备' },
  { value: 'auxiliary', label: '辅助设备' }
]

const EQUIPMENT_STATUS = [
  { value: 0, label: '闲置' },
  { value: 1, label: '在用' },
  { value: 2, label: '维修' },
  { value: 3, label: '报废' }
]

const getTypeName = (type) => {
  const item = EQUIPMENT_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const getStatusName = (status) => {
  const item = EQUIPMENT_STATUS.find(s => s.value === status)
  return item ? item.label : '未知'
}

const getStatusType = (status) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 2) return 'warning'
  if (status === 3) return 'danger'
  return 'info'
}

const isEditing = ref(false)
const equipmentData = ref({})
const formRef = ref(null)
const formData = reactive({
  equipmentName: '',
  equipmentType: '',
  model: '',
  manufacturer: '',
  serialNo: '',
  purchaseDate: '',
  warrantyEnd: '',
  location: '',
  status: 0,
  remark: ''
})
const formRules = {
  equipmentName: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  equipmentType: [{ required: true, message: '请选择设备类型', trigger: 'change' }]
}

const checkLoading = ref(false)
const checkRecords = ref([])
const checkDialogVisible = ref(false)
const checkFormRef = ref(null)
const checkFormData = reactive({
  checkType: 'daily',
  checkItem: '',
  checkStandard: '',
  result: 1,
  checkValue: '',
  remark: ''
})

const maintenanceLoading = ref(false)
const maintenanceRecords = ref([])
const maintenanceDialogVisible = ref(false)
const maintenanceFormRef = ref(null)
const maintenanceFormData = reactive({
  maintenanceType: '日常保养',
  planDate: '',
  maintenanceItem: '',
  maintenanceResult: '',
  cost: 0,
  remark: ''
})

const fetchDetail = async () => {
  try {
    const res = await equipmentApi.detail(route.params.id)
    equipmentData.value = res
    formData.equipmentName = res.equipment_name
    formData.equipmentType = res.equipment_type
    formData.model = res.model || ''
    formData.manufacturer = res.manufacturer || ''
    formData.serialNo = res.serial_no || ''
    formData.purchaseDate = res.purchase_date || ''
    formData.warrantyEnd = res.warranty_end || ''
    formData.location = res.location || ''
    formData.status = res.status
    formData.remark = res.remark || ''
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

const fetchCheckRecords = async () => {
  checkLoading.value = true
  try {
    const res = await equipmentApi.listChecks({
      equipment_id: route.params.id,
      page_size: 100
    })
    checkRecords.value = res.list || []
  } catch (error) {
    console.error('Fetch check records failed:', error)
  } finally {
    checkLoading.value = false
  }
}

const fetchMaintenanceRecords = async () => {
  maintenanceLoading.value = true
  try {
    const res = await equipmentApi.listMaintenances({
      equipment_id: route.params.id,
      page_size: 100
    })
    maintenanceRecords.value = res.list || []
  } catch (error) {
    console.error('Fetch maintenance records failed:', error)
  } finally {
    maintenanceLoading.value = false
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
        await equipmentApi.update(route.params.id, {
          equipment_name: formData.equipmentName,
          equipment_type: formData.equipmentType,
          model: formData.model,
          manufacturer: formData.manufacturer,
          serial_no: formData.serialNo,
          purchase_date: formData.purchaseDate || undefined,
          warranty_end: formData.warrantyEnd || undefined,
          location: formData.location,
          status: formData.status,
          remark: formData.remark
        })
        ElMessage.success('设备已更新')
        isEditing.value = false
        fetchDetail()
      } catch (error) {
        console.error('Save failed:', error)
      }
    }
  })
}

const showCheckDialog = () => {
  checkFormData.checkType = 'daily'
  checkFormData.checkItem = ''
  checkFormData.checkStandard = ''
  checkFormData.result = 1
  checkFormData.checkValue = ''
  checkFormData.remark = ''
  checkDialogVisible.value = true
}

const handleSubmitCheck = async () => {
  try {
    await equipmentApi.createCheck({
      equipment_id: route.params.id,
      check_type: checkFormData.checkType,
      check_item: checkFormData.checkItem,
      check_standard: checkFormData.checkStandard,
      result: checkFormData.result,
      check_value: checkFormData.checkValue,
      remark: checkFormData.remark
    })
    ElMessage.success('点检已提交')
    checkDialogVisible.value = false
    fetchCheckRecords()
  } catch (error) {
    console.error('Submit check failed:', error)
  }
}

const showMaintenanceDialog = () => {
  maintenanceFormData.maintenanceType = '日常保养'
  maintenanceFormData.planDate = ''
  maintenanceFormData.maintenanceItem = ''
  maintenanceFormData.maintenanceResult = ''
  maintenanceFormData.cost = 0
  maintenanceFormData.remark = ''
  maintenanceDialogVisible.value = true
}

const handleSubmitMaintenance = async () => {
  try {
    await equipmentApi.createMaintenance({
      equipment_id: route.params.id,
      maintenance_type: maintenanceFormData.maintenanceType,
      plan_date: maintenanceFormData.planDate || undefined,
      maintenance_item: maintenanceFormData.maintenanceItem,
      maintenance_result: maintenanceFormData.maintenanceResult,
      cost: maintenanceFormData.cost,
      status: 1,
      remark: maintenanceFormData.remark
    })
    ElMessage.success('保养记录已创建')
    maintenanceDialogVisible.value = false
    fetchMaintenanceRecords()
  } catch (error) {
    console.error('Submit maintenance failed:', error)
  }
}

onMounted(() => {
  fetchDetail()
  fetchCheckRecords()
  fetchMaintenanceRecords()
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

.info-card {
  margin-bottom: 20px;
}

.records-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
