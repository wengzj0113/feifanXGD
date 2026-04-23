<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">创建工单</h2>
    </div>

    <el-card>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="130px">
        <el-form-item label="关联需求" prop="demand_id">
          <el-select v-model="form.demand_id" placeholder="请选择定制需求" filterable style="width: 100%">
            <el-option
              v-for="item in demandList"
              :key="item.id"
              :label="`${item.demand_code} - ${item.customer_name}`"
              :value="item.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="设备类型" prop="device_type">
          <el-select v-model="form.device_type" placeholder="请选择设备类型" style="width: 100%" @change="onDeviceTypeChange">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>

        <el-form-item label="产品型号" prop="product_model">
          <el-select
            v-model="form.product_model"
            placeholder="请选择产品型号（决定工序模板）"
            filterable
            allow-create
            clearable
            style="width: 100%"
            @change="onProductModelChange"
          >
            <el-option
              v-for="item in templateOptions"
              :key="item.product_model"
              :label="item.product_model"
              :value="item.product_model"
            >
              <span>{{ item.product_model }}</span>
              <span style="float: right; color: #8492a6; font-size: 12px">{{ item.name }} ({{ item.step_count }}步)</span>
            </el-option>
          </el-select>
          <div v-if="matchedTemplate" class="template-preview">
            <el-tag type="warning" size="small">将使用模板</el-tag>
            <span class="preview-name">{{ matchedTemplate.name }}</span>
            <span class="preview-steps">{{ matchedTemplate.step_count }} 道工序</span>
          </div>
          <div v-else-if="form.product_model && !matchedTemplate" class="template-preview warn">
            <el-tag type="danger" size="small">未匹配模板</el-tag>
            <span class="preview-name">无对应工序模板，创建将失败</span>
          </div>
        </el-form-item>

        <el-form-item label="生产类型" prop="production_type">
          <el-select v-model="form.production_type" placeholder="请选择生产类型" style="width: 100%">
            <el-option
              v-for="item in PRODUCTION_TYPES"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
          <div class="form-tip">
            <el-tag v-if="form.production_type === 'MTO'" type="warning" size="small">按单生产</el-tag>
            <el-tag v-if="form.production_type === 'MTS'" type="success" size="small">备库生产</el-tag>
            <el-tag v-if="form.production_type === 'ATO'" type="info" size="small">配单生产</el-tag>
            <span class="tip-text">{{ currentProductionTypeTip }}</span>
          </div>
        </el-form-item>

        <el-form-item label="计划数量" prop="quantity">
          <el-input-number v-model="form.quantity" :min="1" :max="1000" />
          <span class="form-tip" v-if="form.production_type === 'MTS'">
            <el-tag type="info" size="small">批次模式</el-tag> 将合并为1个批次项追踪
          </span>
          <span class="form-tip" v-else>
            <el-tag type="warning" size="small">单品模式</el-tag> 将为每件产品生成独立序列号
          </span>
        </el-form-item>

        <el-form-item label="批次号" v-if="form.production_type === 'MTS'">
          <el-input v-model="form.batch_no" placeholder="请输入批次号（可选）" style="width: 100%" />
        </el-form-item>

        <el-form-item label="计划开始时间">
          <el-date-picker
            v-model="form.plan_start_date"
            type="date"
            placeholder="选择开始时间"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="计划结束时间">
          <el-date-picker
            v-model="form.plan_end_date"
            type="date"
            placeholder="选择结束时间"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="优先级">
          <el-radio-group v-model="form.priority">
            <el-radio :label="1">紧急</el-radio>
            <el-radio :label="2">高</el-radio>
            <el-radio :label="3">中</el-radio>
            <el-radio :label="4">低</el-radio>
            <el-radio :label="5">最低</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSubmit">
            提 交
          </el-button>
          <el-button @click="handleBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { workOrderApi } from '@/api/workOrder'
import { customDemandApi } from '@/api/customDemand'
import { processTemplateApi } from '@/api/processTemplate'
import { DEVICE_TYPES, PRODUCTION_TYPES } from '@/utils/const'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const demandList = ref([])
const templateOptions = ref([])
const matchedTemplate = ref(null)

const form = reactive({
  demand_id: null,
  device_type: '',
  product_model: '',
  production_type: 'MTO',
  quantity: 1,
  plan_start_date: '',
  plan_end_date: '',
  batch_no: '',
  priority: 5,
  remark: ''
})

const currentProductionTypeTip = computed(() => {
  const type = PRODUCTION_TYPES.find(t => t.value === form.production_type)
  return type ? type.tip : ''
})

const rules = {
  demand_id: [
    { required: true, message: '请选择关联需求', trigger: 'change' }
  ],
  device_type: [
    { required: true, message: '请选择设备类型', trigger: 'change' }
  ]
}

const fetchDemands = async () => {
  try {
    const res = await customDemandApi.list({ status: 2, page_size: 100 })
    demandList.value = res.list
  } catch (error) {
    console.error('Fetch demands failed:', error)
  }
}

const fetchTemplateOptions = async () => {
  try {
    templateOptions.value = await processTemplateApi.options()
  } catch (error) {
    console.error('Fetch template options failed:', error)
  }
}

const onDeviceTypeChange = async () => {
  form.product_model = ''
  matchedTemplate.value = null
  await fetchTemplateOptions()
  // Try to auto-match by device_type
  if (form.device_type) {
    const autoMatched = templateOptions.value.find(t => t.device_type === form.device_type)
    if (autoMatched) {
      form.product_model = autoMatched.product_model
      onProductModelChange()
    }
  }
}

const onProductModelChange = async () => {
  if (!form.product_model) {
    matchedTemplate.value = null
    return
  }
  try {
    const res = await processTemplateApi.match(form.product_model, form.device_type || undefined)
    if (res.matched) {
      matchedTemplate.value = res.template
    } else {
      matchedTemplate.value = null
    }
  } catch (error) {
    console.error('Match template failed:', error)
    matchedTemplate.value = null
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  if (!matchedTemplate.value) {
    ElMessage.error('未找到匹配的工序模板，请先在"工序模板管理"中配置产品型号的模板')
    return
  }

  loading.value = true
  try {
    await workOrderApi.create({
      demand_id: form.demand_id,
      device_type: form.device_type,
      product_model: form.product_model,
      production_type: form.production_type,
      quantity: form.quantity,
      plan_start_date: form.plan_start_date || undefined,
      plan_end_date: form.plan_end_date || undefined,
      batch_no: form.batch_no || undefined,
      priority: form.priority,
      remark: form.remark || undefined
    })
    ElMessage.success('创建成功')
    router.push('/work-order')
  } catch (error) {
    console.error('Create failed:', error)
  } finally {
    loading.value = false
  }
}

const handleBack = () => {
  router.back()
}

onMounted(() => {
  fetchDemands()
  fetchTemplateOptions()
})
</script>

<style scoped>
.form-tip {
  margin-top: 4px;
  font-size: 12px;
  color: #909399;
}
.tip-text {
  margin-left: 8px;
}
.template-preview {
  margin-top: 6px;
  font-size: 12px;
  color: #67c23a;
  display: flex;
  align-items: center;
  gap: 6px;
}
.template-preview.warn {
  color: #f56c6c;
}
.preview-name {
  font-weight: 500;
}
.preview-steps {
  color: #909399;
}
</style>
