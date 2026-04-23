<template>
  <div class="page-container">
    <el-card class="form-card">
      <template #header>
        <span>{{ isEdit ? '编辑证书' : '上传校验证书' }}</span>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        style="max-width: 800px"
      >
        <el-form-item label="设备序列号" prop="device_serial">
          <el-input
            v-model="form.device_serial"
            placeholder="输入设备序列号或扫码"
            :disabled="isEdit"
          >
            <template #append>
              <el-button @click="handleScan">扫码</el-button>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="证书编号" prop="certificate_no">
          <el-input
            v-model="form.certificate_no"
            placeholder="输入校验证书编号"
            :disabled="isEdit"
          />
        </el-form-item>

        <el-form-item label="校验日期" prop="calibration_date">
          <el-date-picker
            v-model="form.calibration_date"
            type="date"
            placeholder="选择校验日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            :disabled="isEdit"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="校验结果" prop="result">
          <el-radio-group v-model="form.result" :disabled="isEdit">
            <el-radio label="pass">合格</el-radio>
            <el-radio label="fail">不合格</el-radio>
            <el-radio label="pending">待检</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="校验机构">
          <el-input v-model="form.calibration_org" placeholder="输入校验机构名称" />
        </el-form-item>

        <el-form-item label="精度等级">
          <el-input v-model="form.accuracy_class" placeholder="输入精度等级，如 0.5级" />
        </el-form-item>

        <el-form-item label="有效期至">
          <el-date-picker
            v-model="form.valid_until"
            type="date"
            placeholder="选择有效期（可选）"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="校验员">
          <el-input v-model="form.calibrator" placeholder="输入校验员姓名" />
        </el-form-item>

        <el-form-item label="复核员">
          <el-input v-model="form.reviewer" placeholder="输入复核员姓名" />
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="输入备注信息"
          />
        </el-form-item>

        <el-form-item label="证书文件">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            accept=".pdf,.jpg,.jpeg,.png"
            drag
          >
            <el-icon class="el-icon--upload"><Upload /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处，或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 PDF、JPG、PNG 格式，单个文件不超过 10MB
              </div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '上传证书' }}
          </el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 查询已有证书 -->
    <el-card v-if="form.device_serial && !isEdit" class="existing-cert-card">
      <template #header>
        <span>该设备已有证书</span>
      </template>
      <div v-if="existingCert">
        <el-alert type="warning" :closable="false" show-icon>
          该设备已有有效的校验证书（{{ existingCert.certificate_no }}），每个设备只能关联一张有效证书。
        </el-alert>
      </div>
      <el-empty v-else description="暂无证书记录" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'
import calibrationApi from '@/api/calibration'

const router = useRouter()

const formRef = ref(null)
const uploadRef = ref(null)
const submitting = ref(false)
const existingCert = ref(null)

const isEdit = computed(() => !!router.currentRoute.value.params.id)

const form = reactive({
  device_serial: '',
  certificate_no: '',
  calibration_date: '',
  result: 'pass',
  calibration_org: '',
  accuracy_class: '',
  valid_until: '',
  calibrator: '',
  reviewer: '',
  remark: ''
})

const rules = {
  device_serial: [
    { required: true, message: '请输入设备序列号', trigger: 'blur' }
  ],
  certificate_no: [
    { required: true, message: '请输入证书编号', trigger: 'blur' }
  ],
  calibration_date: [
    { required: true, message: '请选择校验日期', trigger: 'change' }
  ],
  result: [
    { required: true, message: '请选择校验结果', trigger: 'change' }
  ]
}

let uploadFile = null

// 文件变化
const handleFileChange = (file) => {
  // 检查文件大小
  if (file.size > 10 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 10MB')
    uploadRef.value.clearFiles()
    return
  }
  uploadFile = file.raw
}

// 移除文件
const handleFileRemove = () => {
  uploadFile = null
}

// 扫码（模拟）
const handleScan = () => {
  ElMessage.info('扫码功能需在移动端或扫码枪设备上使用，请手动输入')
}

// 提交表单
const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('device_serial', form.device_serial)
    formData.append('certificate_no', form.certificate_no)
    formData.append('calibration_date', form.calibration_date)
    formData.append('result', form.result)

    if (form.calibration_org) formData.append('calibration_org', form.calibration_org)
    if (form.accuracy_class) formData.append('accuracy_class', form.accuracy_class)
    if (form.valid_until) formData.append('valid_until', form.valid_until)
    if (form.calibrator) formData.append('calibrator', form.calibrator)
    if (form.reviewer) formData.append('reviewer', form.reviewer)
    if (form.remark) formData.append('remark', form.remark)
    if (uploadFile) formData.append('file', uploadFile)

    await calibrationApi.upload(formData)
    ElMessage.success('证书上传成功')
    router.push('/calibration')
  } catch (error) {
    console.error('Upload failed:', error)
    ElMessage.error(error.message || '上传失败')
  } finally {
    submitting.value = false
  }
}

// 取消
const handleCancel = () => {
  router.back()
}

// 查询已有证书
const checkExistingCert = async () => {
  if (!form.device_serial || isEdit.value) return
  try {
    const res = await calibrationApi.getByDevice(form.device_serial)
    existingCert.value = res
  } catch (error) {
    existingCert.value = null
  }
}

onMounted(() => {
  // 如果是编辑模式，加载证书详情
  if (isEdit.value) {
    const certId = router.currentRoute.value.params.id
    loadCertDetail(certId)
  }
})

const loadCertDetail = async (certId) => {
  try {
    const res = await calibrationApi.detail(certId)
    Object.assign(form, {
      device_serial: res.device_serial,
      certificate_no: res.certificate_no,
      calibration_date: res.calibration_date?.split('T')[0],
      result: res.result,
      calibration_org: res.calibration_org,
      accuracy_class: res.accuracy_class,
      valid_until: res.valid_until?.split('T')[0],
      calibrator: res.calibrator,
      reviewer: res.reviewer,
      remark: res.remark
    })
  } catch (error) {
    console.error('Load detail failed:', error)
  }
}
</script>

<style scoped>
.form-card {
  margin-bottom: 20px;
}

.existing-cert-card {
  margin-top: 20px;
}

.el-upload__tip {
  color: #909399;
  font-size: 12px;
  margin-top: 7px;
}
</style>
