<template>
  <el-dialog v-model="visible" title="从文件导入BOM" width="900px" @close="handleClose">
    <!-- 步骤条 -->
    <el-steps :active="step" finish-status="success" style="margin-bottom: 24px">
      <el-step title="上传文件" description="选择 xlsx / xls / csv 文件" />
      <el-step title="确认映射" description="核对列字段对应关系" />
    </el-steps>

    <!-- 步骤1：上传文件 -->
    <div v-if="step === 0">
      <el-upload
        ref="uploadRef"
        class="import-upload"
        drag
        :auto-upload="false"
        :accept="'.xlsx,.xls,.csv'"
        :limit="1"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处，或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">支持 .xlsx / .xls / .csv 文件，建议不超过 5000 行</div>
        </template>
      </el-upload>
    </div>

    <!-- 步骤2：确认映射 + 预览 -->
    <div v-if="step === 1">
      <!-- 字段映射表格 -->
      <el-alert type="info" :closable="false" style="margin-bottom: 16px">
        已根据表头自动识别字段，请确认各列的映射关系。如有误差可在下表中手动调整列索引。
      </el-alert>

      <el-form label-width="120px" style="margin-bottom: 16px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="设备类型 *" required>
              <el-input-number v-model="bomMapping.device_type" :min="0" placeholder="列索引" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="产品型号">
              <el-input-number v-model="bomMapping.product_model" :min="0" placeholder="列索引" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="版本">
              <el-input-number v-model="bomMapping.version" :min="0" placeholder="列索引" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <el-divider>物料明细列映射</el-divider>

      <el-form label-width="120px" style="margin-bottom: 16px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="物料编码 *" required>
              <el-input-number v-model="itemMapping.part_code" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="物料名称 *" required>
              <el-input-number v-model="itemMapping.part_name" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="规格">
              <el-input-number v-model="itemMapping.spec" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="用量">
              <el-input-number v-model="itemMapping.quantity" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="单位">
              <el-input-number v-model="itemMapping.unit" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="层级">
              <el-input-number v-model="itemMapping.level" :min="0" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <!-- 数据预览（仅显示有数据的列） -->
      <div style="margin-bottom: 8px">
        <span style="color: #909399; font-size: 13px">
          共 {{ previewData.total_rows }} 行，预览前5行：
        </span>
      </div>

      <el-table :data="previewData.preview" border size="small" max-height="300" style="margin-bottom: 8px">
        <el-table-column
          v-for="(col, idx) in previewData.columns"
          :key="idx"
          :label="col"
          :prop="'col_' + idx"
          min-width="120"
        >
          <template #default="{ row }">
            <span :class="{
              'mapped-col': isMapped(idx, bomMapping) || isMapped(idx, itemMapping),
              'required-col': isRequiredCol(idx)
            }">{{ row[idx] }}</span>
          </template>
        </el-table-column>
      </el-table>
      <div style="color: #909399; font-size: 12px; margin-bottom: 8px">
        <span style="color: #67c23a">● 绿色</span> = 已映射字段 &nbsp;
        <span style="color: #f56c6c">● 红色</span> = 必填字段（物料编码/名称）
      </div>

      <el-statistic title="有效物料行" :value="previewData.valid_rows" />
    </div>

    <!-- 步骤3：导入结果 -->
    <div v-if="step === 2" style="text-align: center; padding: 20px">
      <el-result
        v-if="importSuccess"
        icon="success"
        :title="importResult.message"
        :sub-title="`BOM编码: ${importResult.bom_code}，共导入 ${importResult.item_count} 条物料`"
      />
      <el-result
        v-else
        icon="error"
        title="导入失败"
        :sub-title="importError"
      />
    </div>

    <template #footer>
      <span v-if="step < 2">
        <el-button @click="handleClose">取消</el-button>
        <el-button v-if="step === 1" @click="step = 0">重新上传</el-button>
        <el-button v-if="step === 0" type="primary" :disabled="!selectedFile" :loading="previewLoading" @click="handlePreview">
          解析文件
        </el-button>
        <el-button v-if="step === 1" type="primary" :disabled="!canImport" :loading="importLoading" @click="handleImport">
          确认导入
        </el-button>
      </span>
      <span v-else>
        <el-button type="primary" @click="handleClose">完成</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { bomApi } from '@/api/bom'

const props = defineProps({
  modelValue: { type: Boolean, default: false }
})
const emit = defineEmits(['update:modelValue', 'success'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

const step = ref(0)
const selectedFile = ref(null)
const previewLoading = ref(false)
const importLoading = ref(false)
const importSuccess = ref(false)
const importResult = ref({})
const importError = ref('')
const uploadRef = ref(null)

// 预览数据
const previewData = reactive({
  columns: [],
  total_rows: 0,
  valid_rows: 0,
  preview: [],
})

// 映射：字段名 → 列索引（-1 表示未映射）
const bomMapping = reactive({
  device_type: -1,
  product_model: -1,
  version: -1,
})
const itemMapping = reactive({
  part_code: -1,
  part_name: -1,
  spec: -1,
  quantity: -1,
  unit: -1,
  level: -1,
})

const canImport = computed(() => {
  return selectedFile.value
    && bomMapping.device_type >= 0
    && itemMapping.part_code >= 0
    && itemMapping.part_name >= 0
})

function handleFileChange(file) {
  selectedFile.value = file.raw
}

function handleFileRemove() {
  selectedFile.value = null
  step.value = 0
}

async function handlePreview() {
  if (!selectedFile.value) return
  previewLoading.value = true
  try {
    const res = await bomApi.importPreview(selectedFile.value)
    previewData.columns = res.columns
    previewData.total_rows = res.total_rows
    previewData.valid_rows = res.valid_rows
    previewData.preview = res.preview

    // 填充自动识别的映射
    for (const [field, col] of Object.entries(res.bom_mapping || {})) {
      if (field in bomMapping) bomMapping[field] = col
    }
    for (const [field, col] of Object.entries(res.item_mapping || {})) {
      if (field in itemMapping) itemMapping[field] = col
    }

    step.value = 1
  } catch (err) {
    ElMessage.error(err.message || '文件解析失败')
  } finally {
    previewLoading.value = false
  }
}

async function handleImport() {
  if (!canImport.value) {
    ElMessage.warning('请填写必填映射字段（设备类型、物料编码、物料名称）')
    return
  }
  importLoading.value = true
  try {
    const res = await bomApi.importBom(selectedFile.value, bomMapping, itemMapping)
    importSuccess.value = true
    importResult.value = res
    step.value = 2
    emit('success', res)
  } catch (err) {
    importSuccess.value = false
    importError.value = err.message || '导入失败'
    step.value = 2
  } finally {
    importLoading.value = false
  }
}

function isMapped(idx, mapping) {
  return Object.values(mapping).includes(idx)
}

function isRequiredCol(idx) {
  return idx === itemMapping.part_code || idx === itemMapping.part_name
}

function handleClose() {
  visible.value = false
}
</script>

<style scoped>
.import-upload {
  width: 100%;
}
.mapped-col {
  color: #67c23a;
  font-weight: 500;
}
.required-col {
  color: #f56c6c;
  font-weight: 600;
}
</style>