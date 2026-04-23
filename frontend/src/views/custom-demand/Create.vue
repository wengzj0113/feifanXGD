<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">新建定制需求</h2>
    </div>

    <el-card>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="客户名称" prop="customer_name">
          <el-input v-model="form.customer_name" placeholder="请输入客户名称" />
        </el-form-item>

        <el-form-item label="设备类型" prop="device_type">
          <el-select v-model="form.device_type" placeholder="请选择设备类型" style="width: 100%">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>

        <el-form-item label="交付时间" prop="delivery_time">
          <el-date-picker
            v-model="form.delivery_time"
            type="date"
            placeholder="选择交付时间"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="非标参数">
          <el-input
            v-model="form.spec_param_text"
            type="textarea"
            :rows="3"
            placeholder="请输入非标参数，JSON格式，如：{&quot;voltage&quot;: &quot;0-5V&quot;}"
          />
        </el-form-item>

        <el-form-item label="设计要求">
          <el-input
            v-model="form.design_require"
            type="textarea"
            :rows="4"
            placeholder="请输入设计要求"
          />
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
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { customDemandApi } from '@/api/customDemand'
import { DEVICE_TYPES } from '@/utils/const'

const router = useRouter()
const formRef = ref()
const loading = ref(false)

const form = reactive({
  customer_name: '',
  device_type: '',
  delivery_time: '',
  spec_param_text: '',
  design_require: ''
})

const rules = {
  customer_name: [
    { required: true, message: '请输入客户名称', trigger: 'blur' }
  ],
  device_type: [
    { required: true, message: '请选择设备类型', trigger: 'change' }
  ],
  delivery_time: [
    { required: true, message: '请选择交付时间', trigger: 'change' }
  ]
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    let spec_param = null
    if (form.spec_param_text) {
      try {
        spec_param = JSON.parse(form.spec_param_text)
      } catch {
        ElMessage.warning('非标参数JSON格式不正确')
        loading.value = false
        return
      }
    }

    await customDemandApi.create({
      customer_name: form.customer_name,
      device_type: form.device_type,
      delivery_time: form.delivery_time,
      spec_param,
      design_require: form.design_require
    })
    ElMessage.success('创建成功')
    router.push('/custom-demand')
  } catch (error) {
    console.error('Create failed:', error)
  } finally {
    loading.value = false
  }
}

const handleBack = () => {
  router.back()
}
</script>
