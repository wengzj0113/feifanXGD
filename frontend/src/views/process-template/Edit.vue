<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">{{ isEdit ? '编辑工序模板' : '新建工序模板' }}</h2>
      <div>
        <el-button @click="handleBack">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </div>
    </div>

    <el-card>
      <!-- 基本信息 -->
      <el-form ref="formRef" :model="form" :rules="rules" label-width="130px">
        <el-row :gutter="24">
          <el-col :span="12">
            <el-form-item label="模板名称" prop="name">
              <el-input v-model="form.name" placeholder="如：检测设备-标准工序" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="产品型号" prop="product_model">
              <el-input
                v-model="form.product_model"
                placeholder="如：TEST-2024-PRO（唯一标识）"
                :disabled="isEdit"
              />
              <div class="form-tip">产品型号是唯一标识，创建后不可修改</div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备类型">
              <el-select v-model="form.device_type" placeholder="选择设备类型（可选）" clearable style="width: 100%">
                <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设为默认模板">
              <el-switch v-model="form.is_default" :disabled="isEdit && !form.is_default && hasOtherDefault" />
              <div class="form-tip">当无型号匹配时，降级使用此模板</div>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="描述">
              <el-input v-model="form.description" type="textarea" :rows="2" placeholder="模板描述（可选）" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <el-divider content-position="left">
        工序步骤
        <span class="step-count">共 {{ steps.length }} 步</span>
      </el-divider>

      <!-- 拖拽排序的步骤列表 -->
      <el-table
        :data="steps"
        row-key="tempId"
        style="width: 100%"
        @row-contextmenu="handleRowContextMenu"
      >
        <el-table-column width="50" align="center">
          <template #default>
            <el-icon class="drag-handle" style="cursor: grab; color: #909399">
              <Rank />
            </el-icon>
          </template>
        </el-table-column>
        <el-table-column prop="process_order" label="序号" width="70" align="center">
          <template #default="{ $index }">
            <span>{{ $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="工序名称" min-width="160">
          <template #default="{ row, $index }">
            <el-input v-model="row.process_name" placeholder="如：初调" @change="onStepChange($index)" />
          </template>
        </el-table-column>
        <el-table-column label="是否必做" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_required ? 'danger' : 'info'" size="small">
              {{ row.is_required ? '必做' : '可跳' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="必做" width="70" align="center">
          <template #default="{ row }">
            <el-switch v-model="row.is_required" size="small" @change="onStepChange()" />
          </template>
        </el-table-column>
        <el-table-column label="预计工时(h)" width="120" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.default_duration_hours"
              :min="0"
              :max="999"
              size="small"
              controls-position="right"
              style="width: 90px"
              @change="onStepChange()"
            />
          </template>
        </el-table-column>
        <el-table-column label="说明" min-width="160">
          <template #default="{ row }">
            <el-input v-model="row.description" placeholder="工序说明/SOP（可选）" @change="onStepChange()" />
          </template>
        </el-table-column>
        <el-table-column width="60" align="center">
          <template #default="{ $index }">
            <el-button type="danger" link size="small" @click="handleRemoveStep($index)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 空状态提示 -->
      <el-empty v-if="!steps.length" description="暂无工序步骤，请添加" :image-size="60" style="margin: 20px 0" />

      <!-- 添加步骤按钮 -->
      <div style="margin-top: 12px">
        <el-button type="primary" plain @click="handleAddStep">
          <el-icon><Plus /></el-icon>
          添加工序步骤
        </el-button>
        <el-dropdown @command="handleImportTemplate" trigger="click">
          <el-button plain>
            导入标准工序
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="simple">
                <span class="template-option">
                  <strong>简单版（通用）</strong>
                  <small>5步 · 适用于成熟机型快速工单</small>
                </span>
              </el-dropdown-item>
              <el-dropdown-item command="standard">
                <span class="template-option">
                  <strong>标准版（通用）</strong>
                  <small>13步 · 适用于常规非标设备（主力）</small>
                </span>
              </el-dropdown-item>
              <el-dropdown-item command="detailed">
                <span class="template-option">
                  <strong>详细版（大型设备）</strong>
                  <small>19步 · 适用于大型/首台套设备</small>
                </span>
              </el-dropdown-item>
              <el-dropdown-item command="onsite">
                <span class="template-option">
                  <strong>落地执行版（现场调试）</strong>
                  <small>14步 · 适用于客户端现场安装调试</small>
                </span>
              </el-dropdown-item>
              <el-dropdown-item command="formation">
                <span class="template-option">
                  <strong>化成/分容设备版</strong>
                  <small>13步 · 适用于压力化成设备</small>
                </span>
              </el-dropdown-item>
              <el-dropdown-item command="ocv">
                <span class="template-option">
                  <strong>OCV检测设备版</strong>
                  <small>12步 · 适用于OCV开路电压检测</small>
                </span>
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Delete, Rank, ArrowDown } from '@element-plus/icons-vue'
import { processTemplateApi } from '@/api/processTemplate'
import { DEVICE_TYPES } from '@/utils/const'

const route = useRoute()
const router = useRouter()
const formRef = ref()
const saving = ref(false)
const steps = ref([])
let tempIdCounter = -1

const isEdit = computed(() => !!route.params.id)
const hasOtherDefault = ref(false)

const form = reactive({
  name: '',
  product_model: '',
  device_type: '',
  description: '',
  is_default: false
})

const rules = {
  name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  product_model: [
    { required: true, message: '请输入产品型号', trigger: 'blur' },
    { pattern: /^(?!__DEFAULT__).+$/, message: '不可使用 __DEFAULT__ 作为型号名', trigger: 'blur' }
  ]
}

const onStepChange = () => {}

const handleAddStep = () => {
  const newStep = {
    tempId: --tempIdCounter,
    process_name: '',
    process_order: steps.value.length + 1,
    is_required: true,
    default_duration_hours: null,
    description: ''
  }
  steps.value.push(newStep)
}

// 预设工序模板库（锂电池设备专用）
const PROCESS_TEMPLATES = {
  simple: [
    { process_name: '方案设计',       is_required: true,  default_duration_hours: 8,   description: '技术方案、出图' },
    { process_name: '采购齐料',       is_required: true,  default_duration_hours: 48,  description: '物料采购、入库' },
    { process_name: '整机组装',       is_required: true,  default_duration_hours: 24,  description: '机械装配、电气接线' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 16,  description: '电气、软件联调' },
    { process_name: '出厂检验',       is_required: true,  default_duration_hours: 8,   description: 'QC终检、试运行' },
  ],
  standard: [
    { process_name: '需求分析',       is_required: true,  default_duration_hours: 8,   description: '客户需求确认、技术对接' },
    { process_name: '方案设计',       is_required: true,  default_duration_hours: 16,  description: '总体方案、技术路线' },
    { process_name: '详细设计',       is_required: true,  default_duration_hours: 24,  description: '工程图纸、BOM清单' },
    { process_name: '采购齐料',       is_required: true,  default_duration_hours: 72,  description: '物料采购、仓库齐料' },
    { process_name: '部件加工',       is_required: true,  default_duration_hours: 48,  description: '非标件加工、表面处理' },
    { process_name: '整机组装',       is_required: true,  default_duration_hours: 32,  description: '机械装配、电气安装' },
    { process_name: '机械调试',       is_required: true,  default_duration_hours: 16,  description: '机械精度、运动测试' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 16,  description: '电气接线、PLC调试' },
    { process_name: '软件调试',       is_required: true,  default_duration_hours: 16,  description: '上位机、通讯调试' },
    { process_name: '老化测试',       is_required: false, default_duration_hours: 72,  description: '72h连续运行测试（可选）' },
    { process_name: '参数整定',       is_required: true,  default_duration_hours: 8,   description: '工艺参数优化' },
    { process_name: '精度校验',       is_required: true,  default_duration_hours: 8,   description: '测量精度校准' },
    { process_name: '出厂检验',       is_required: true,  default_duration_hours: 8,   description: 'QC检验、出厂报告' },
  ],
  detailed: [
    { process_name: '需求确认',       is_required: true,  default_duration_hours: 8,   description: '技术协议、方案评审' },
    { process_name: '方案评审',       is_required: true,  default_duration_hours: 8,   description: '内部方案评审、客户确认' },
    { process_name: '详细设计',       is_required: true,  default_duration_hours: 48,  description: '全部工程图纸、三维建模' },
    { process_name: '设计评审',       is_required: true,  default_duration_hours: 8,   description: 'DFMEA、设计验证' },
    { process_name: '采购齐料',       is_required: true,  default_duration_hours: 96,  description: '长周期物料采购、齐料清点' },
    { process_name: '部件加工',       is_required: true,  default_duration_hours: 72,  description: '大型结构件加工、装配' },
    { process_name: '机械装配',       is_required: true,  default_duration_hours: 48,  description: '总装、精度调整' },
    { process_name: '机械调试',       is_required: true,  default_duration_hours: 24,  description: '机械性能测试' },
    { process_name: '电气装配',       is_required: true,  default_duration_hours: 24,  description: '电气柜装配、电缆敷设' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 24,  description: 'PLC程序、变频器调试' },
    { process_name: '软件调试',       is_required: true,  default_duration_hours: 24,  description: '上位机软件、数据库配置' },
    { process_name: '老化测试',       is_required: false, default_duration_hours: 120, description: '120h连续运行测试（可选）' },
    { process_name: '整机联调',       is_required: true,  default_duration_hours: 32,  description: '机电软联合调试' },
    { process_name: '参数整定',       is_required: true,  default_duration_hours: 16,  description: '工艺参数优化确认' },
    { process_name: '精度校验',       is_required: true,  default_duration_hours: 8,   description: '测量系统校准' },
    { process_name: 'OCV/DCIR检测',  is_required: true,  default_duration_hours: 16,  description: '开路电压、内阻测试验证' },
    { process_name: '品质终检',       is_required: true,  default_duration_hours: 8,   description: 'QC全面检验' },
    { process_name: '试运行',         is_required: true,  default_duration_hours: 24,  description: '模拟生产运行' },
    { process_name: '终验收',         is_required: true,  default_duration_hours: 8,   description: '客户终验、签字确认' },
  ],
  onsite: [
    { process_name: '现场准备',       is_required: true,  default_duration_hours: 8,   description: '场地、基础就位确认' },
    { process_name: '设备就位',       is_required: true,  default_duration_hours: 8,   description: '设备搬运、定位固定' },
    { process_name: '电气接线',       is_required: true,  default_duration_hours: 16,  description: '主电缆、控制柜接线' },
    { process_name: '气路/管路连接',  is_required: true,  default_duration_hours: 12,  description: '气管、水管、冷却管路' },
    { process_name: '设备上电',       is_required: true,  default_duration_hours: 4,   description: '安全检查、初次上电' },
    { process_name: '机械调试',       is_required: true,  default_duration_hours: 16,  description: '机械原点、回零调试' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 16,  description: '电气信号、PLC联调' },
    { process_name: '软件调试',       is_required: true,  default_duration_hours: 16,  description: '上位机、通讯网络配置' },
    { process_name: 'OCV检测',       is_required: true,  default_duration_hours: 8,   description: '开路电压采集验证' },
    { process_name: '气密性检测',     is_required: true,  default_duration_hours: 8,   description: '气路密封性测试' },
    { process_name: '参数验证',       is_required: true,  default_duration_hours: 8,   description: '工艺参数确认、写入' },
    { process_name: '老化运行',       is_required: false, default_duration_hours: 48,  description: '带料老化运行（可选）' },
    { process_name: '客户验收签字',   is_required: true,  default_duration_hours: 4,   description: '客户终验收、签字' },
    { process_name: '资料移交',       is_required: true,  default_duration_hours: 8,   description: '图纸、说明书、合格证移交' },
  ],
  formation: [
    { process_name: '方案设计',       is_required: true,  default_duration_hours: 16,  description: '化成工艺方案设计' },
    { process_name: '采购齐料',       is_required: true,  default_duration_hours: 72,  description: '专用夹具、气缸采购' },
    { process_name: '结构件加工',     is_required: true,  default_duration_hours: 48,  description: '压力腔体、框架加工' },
    { process_name: '整机组装',       is_required: true,  default_duration_hours: 32,  description: '机械装配、压力机构安装' },
    { process_name: '压力机构调试',   is_required: true,  default_duration_hours: 24,  description: '压力标定、行程调试' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 24,  description: 'PLC、变频器、充放电模块' },
    { process_name: '温控系统调试',   is_required: true,  default_duration_hours: 16,  description: '温控精度±1°C验证' },
    { process_name: '气密性检测',     is_required: true,  default_duration_hours: 8,   description: '压力腔气密性测试' },
    { process_name: '充放电测试',     is_required: true,  default_duration_hours: 48,  description: '小批量电芯化成测试' },
    { process_name: '精度校验',       is_required: true,  default_duration_hours: 8,   description: '电压、电流精度校准' },
    { process_name: '老化测试',       is_required: false, default_duration_hours: 72,  description: '连续充放电老化测试' },
    { process_name: '品质终检',       is_required: true,  default_duration_hours: 8,   description: 'QC全面检验' },
    { process_name: '出厂检验',       is_required: true,  default_duration_hours: 8,   description: '出厂检验报告' },
  ],
  ocv: [
    { process_name: '方案设计',       is_required: true,  default_duration_hours: 12,  description: 'OCV检测方案设计' },
    { process_name: '采购齐料',       is_required: true,  default_duration_hours: 48,  description: '探针、治具采购' },
    { process_name: '机械装配',       is_required: true,  default_duration_hours: 24,  description: '输送机构、探针塔安装' },
    { process_name: '电气装配',       is_required: true,  default_duration_hours: 16,  description: '控制柜、电缆、传感器' },
    { process_name: '探针治具调试',   is_required: true,  default_duration_hours: 16,  description: '探针对位、压力调试' },
    { process_name: '电气调试',       is_required: true,  default_duration_hours: 16,  description: 'PLC、运动控制调试' },
    { process_name: '软件调试',       is_required: true,  default_duration_hours: 16,  description: '上位机、数据采集配置' },
    { process_name: 'OCV精度校准',   is_required: true,  default_duration_hours: 12,  description: '电压采集精度校准（±1mV）' },
    { process_name: '内阻测试验证',   is_required: true,  default_duration_hours: 8,   description: 'ACIR/DCIR测试验证' },
    { process_name: '老化测试',       is_required: false, default_duration_hours: 48,  description: '连续运行稳定性测试' },
    { process_name: '品质终检',       is_required: true,  default_duration_hours: 8,   description: 'QC全面检验' },
    { process_name: '出厂检验',       is_required: true,  default_duration_hours: 8,   description: '出厂检验报告' },
  ],
}

const handleImportTemplate = (key) => {
  const template = PROCESS_TEMPLATES[key]
  if (!template) return
  const startOrder = steps.value.length
  template.forEach((d, i) => {
    steps.value.push({
      tempId: --tempIdCounter,
      process_name: d.process_name,
      process_order: startOrder + i + 1,
      is_required: d.is_required,
      default_duration_hours: d.default_duration_hours,
      description: d.description || ''
    })
  })
}

const handleRemoveStep = (index) => {
  steps.value.splice(index, 1)
  // 重新编号
  steps.value.forEach((s, i) => { s.process_order = i + 1 })
}

const handleRowContextMenu = (row, _event) => {
  // Simple up/down move using context menu
}

const handleBack = () => {
  router.back()
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  if (!steps.value.length) {
    ElMessage.warning('请至少添加一道工序步骤')
    return
  }

  const invalidSteps = steps.value.filter(s => !s.process_name.trim())
  if (invalidSteps.length) {
    ElMessage.warning('工序名称不能为空')
    return
  }

  saving.value = true
  try {
    const payload = {
      name: form.name,
      product_model: form.product_model,
      device_type: form.device_type || undefined,
      description: form.description || undefined,
      is_default: form.is_default,
      steps: steps.value.map((s, i) => ({
        process_name: s.process_name,
        process_order: i + 1,
        is_required: s.is_required,
        default_duration_hours: s.default_duration_hours || undefined,
        description: s.description || undefined
      }))
    }

    if (isEdit.value) {
      await processTemplateApi.update(route.params.id, {
        name: form.name,
        device_type: form.device_type || undefined,
        description: form.description || undefined,
        is_default: form.is_default
      })
      await processTemplateApi.updateSteps(route.params.id, { steps: payload.steps })
      ElMessage.success('工序模板已更新')
    } else {
      await processTemplateApi.create(payload)
      ElMessage.success('工序模板创建成功')
    }
    router.push('/process-template')
  } catch (error) {
    console.error('Save failed:', error)
  } finally {
    saving.value = false
  }
}

const loadTemplate = async (id) => {
  try {
    const data = await processTemplateApi.detail(id)
    form.name = data.name
    form.product_model = data.product_model
    form.device_type = data.device_type || ''
    form.description = data.description || ''
    form.is_default = data.is_default
    steps.value = data.steps.map((s, i) => ({
      tempId: s.id,
      process_name: s.process_name,
      process_order: i + 1,
      is_required: s.is_required,
      default_duration_hours: s.default_duration_hours,
      description: s.description || ''
    }))
  } catch (error) {
    console.error('Load template failed:', error)
    ElMessage.error('加载模板失败')
  }
}

onMounted(async () => {
  // Check if there are other default templates (for disabling switch)
  try {
    const res = await processTemplateApi.list({ status: 1 })
    const others = res.list.filter(t => t.is_default)
    hasOtherDefault.value = others.length > (isEdit.value && route.params.id ? 1 : 0)
  } catch (e) {}

  if (isEdit.value) {
    await loadTemplate(route.params.id)
  }
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}
.step-count {
  font-size: 13px;
  font-weight: normal;
  color: #909399;
  margin-left: 8px;
}
.drag-handle:hover {
  color: #409eff;
}
.template-option {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}
.template-option strong {
  font-size: 13px;
}
.template-option small {
  font-size: 11px;
  color: #909399;
}
</style>
