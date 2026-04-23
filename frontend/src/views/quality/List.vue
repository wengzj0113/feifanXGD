<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">质量检验</h2>
      <div class="header-actions">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange">
          <el-tab-pane label="来料检验 (IQC)" name="iqc" />
          <el-tab-pane label="过程检验 (PQC)" name="pqc" />
          <el-tab-pane label="出货检验 (OQC)" name="oqc" />
        </el-tabs>
        <el-button type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          新建检验
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="检验总数" :value="stats.total">
            <template #prefix><el-icon color="#409eff"><Box /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="合格" :value="stats.pass">
            <template #prefix><el-icon color="#67c23a"><CircleCheck /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="不合格" :value="stats.fail">
            <template #prefix><el-icon color="#f56c6c"><CircleClose /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="合格率" :value="stats.pass_rate + '%'">
            <template #prefix><el-icon color="#e6a23c"><DataLine /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 搜索筛选 -->
    <el-card style="margin-bottom: 20px">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="检验单号">
          <el-input v-model="searchForm.keyword" placeholder="输入单号" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item label="检验结果">
          <el-select v-model="searchForm.result" placeholder="全部" clearable style="width: 120px">
            <el-option label="合格" value="pass" />
            <el-option label="不合格" value="fail" />
            <el-option label="让步接收" value="concession" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 检验记录列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="inspection_no" label="检验单号" width="180">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.inspection_no }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="part_code" label="物料编码" width="130" />
        <el-table-column prop="part_name" label="物料名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="batch_no" label="批次号" width="120" />
        <el-table-column prop="quantity" label="送检数量" width="100" align="center" />
        <el-table-column prop="inspector_name" label="检验员" width="100" />
        <el-table-column prop="inspection_time" label="检验时间" width="160">
          <template #default="{ row }">
            {{ row.inspection_time ? formatDateTime(row.inspection_time) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="result" label="结果" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getResultType(row.result)" size="small">{{ row.result_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="defective_qty" label="不良数" width="80" align="center" />
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button v-if="row.status === 'pending'" type="warning" link @click="handleStart(row)">开始</el-button>
            <el-button v-if="row.status === 'in_progress'" type="success" link @click="handleSubmit(row)">提交</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 新建检验对话框 -->
    <el-dialog v-model="createVisible" title="新建检验单" width="700px" @closed="resetCreateForm">
      <el-form ref="createFormRef" :model="createForm" :rules="createRules" label-width="100px">
        <el-form-item label="检验类型" prop="inspection_type">
          <el-radio-group v-model="createForm.inspection_type">
            <el-radio label="iqc">来料检验 (IQC)</el-radio>
            <el-radio label="pqc">过程检验 (PQC)</el-radio>
            <el-radio label="oqc">出货检验 (OQC)</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="物料编码" prop="part_code">
          <el-input v-model="createForm.part_code" placeholder="输入物料编码" />
        </el-form-item>
        <el-form-item label="物料名称" prop="part_name">
          <el-input v-model="createForm.part_name" placeholder="输入物料名称" />
        </el-form-item>
        <el-form-item label="批次号">
          <el-input v-model="createForm.batch_no" placeholder="输入批次号" />
        </el-form-item>
        <el-row>
          <el-col :span="12">
            <el-form-item label="送检数量" prop="quantity">
              <el-input-number v-model="createForm.quantity" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="抽检数量">
              <el-input-number v-model="createForm.sample_size" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider content-position="left">检验项目</el-divider>
        <div v-for="(item, idx) in createForm.items" :key="idx" class="inspection-item">
          <el-row :gutter="10">
            <el-col :span="8">
              <el-form-item label="项目名称">
                <el-input v-model="item.item_name" placeholder="检验项目" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="检验标准">
                <el-input v-model="item.standard" placeholder="标准值" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="实测值">
                <el-input v-model="item.actual_value" placeholder="实测值" />
              </el-form-item>
            </el-col>
          </el-row>
        </div>
        <el-button type="primary" link @click="addInspectionItem">+ 添加检验项</el-button>
        <el-form-item label="备注">
          <el-input v-model="createForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreateSubmit">提交</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="检验详情" width="800px">
      <el-descriptions v-if="currentRecord" :column="2" border>
        <el-descriptions-item label="检验单号"><strong>{{ currentRecord.inspection_no }}</strong></el-descriptions-item>
        <el-descriptions-item label="检验类型">{{ currentRecord.inspection_type_name }}</el-descriptions-item>
        <el-descriptions-item label="物料编码">{{ currentRecord.part_code }}</el-descriptions-item>
        <el-descriptions-item label="物料名称">{{ currentRecord.part_name }}</el-descriptions-item>
        <el-descriptions-item label="批次号">{{ currentRecord.batch_no }}</el-descriptions-item>
        <el-descriptions-item label="送检数量">{{ currentRecord.quantity }}</el-descriptions-item>
        <el-descriptions-item label="检验员">{{ currentRecord.inspector_name }}</el-descriptions-item>
        <el-descriptions-item label="检验结果">
          <el-tag :type="getResultType(currentRecord.result)">{{ currentRecord.result_name }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="不良数量">{{ currentRecord.defective_qty }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentRecord.remark || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">检验项目明细</el-divider>
      <el-table :data="currentRecord?.items || []" border size="small">
        <el-table-column prop="item_name" label="项目" width="150" />
        <el-table-column prop="standard" label="标准" width="100" />
        <el-table-column prop="actual_value" label="实测值" width="100" />
        <el-table-column prop="upper_limit" label="上限" width="80" />
        <el-table-column prop="lower_limit" label="下限" width="80" />
        <el-table-column label="判定" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_pass === 'yes' ? 'success' : 'danger'" size="small">
              {{ row.is_pass === 'yes' ? '合格' : '不合格' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" />
      </el-table>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button v-if="currentRecord?.status === 'in_progress'" type="success" @click="handleSubmitFromDetail">
          提交结果
        </el-button>
      </template>
    </el-dialog>

    <!-- 提交结果对话框 -->
    <el-dialog v-model="submitVisible" title="提交检验结果" width="500px">
      <el-form ref="submitFormRef" :model="submitForm" label-width="100px">
        <el-form-item label="检验单号">
          <span>{{ currentRecord?.inspection_no }}</span>
        </el-form-item>
        <el-form-item label="检验结果" prop="result">
          <el-radio-group v-model="submitForm.result">
            <el-radio label="pass">合格</el-radio>
            <el-radio label="fail">不合格</el-radio>
            <el-radio label="concession">让步接收</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="不良数量">
          <el-input-number v-model="submitForm.defective_qty" :min="0" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="submitForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="submitVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitConfirm">确认提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Box, CircleCheck, CircleClose, DataLine } from '@element-plus/icons-vue'
import { qualityApi } from '@/api/quality'

const activeTab = ref('iqc')
const loading = ref(false)
const tableData = ref([])
const currentRecord = ref(null)
const stats = reactive({ total: 0, pass: 0, fail: 0, pass_rate: 0 })

const searchForm = reactive({
  keyword: '',
  result: '',
  dateRange: null
})

const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

// 创建表单
const createVisible = ref(false)
const createFormRef = ref(null)
const submitting = ref(false)
const createForm = reactive({
  inspection_type: 'iqc',
  part_code: '',
  part_name: '',
  batch_no: '',
  quantity: 1,
  sample_size: 0,
  items: [],
  remark: ''
})

const createRules = {
  inspection_type: [{ required: true, message: '请选择检验类型', trigger: 'change' }],
  part_code: [{ required: true, message: '请输入物料编码', trigger: 'blur' }],
  part_name: [{ required: true, message: '请输入物料名称', trigger: 'blur' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }]
}

// 详情/提交
const detailVisible = ref(false)
const submitVisible = ref(false)
const submitFormRef = ref(null)
const submitForm = reactive({
  result: 'pass',
  defective_qty: 0,
  remark: ''
})

const getResultType = (result) => {
  return { pass: 'success', fail: 'danger', concession: 'warning' }[result] || 'info'
}

const formatDateTime = (dt) => {
  if (!dt) return '-'
  return new Date(dt).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      inspection_type: activeTab.value
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.result) params.result = searchForm.result
    if (searchForm.dateRange?.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }

    const res = await qualityApi.list(params)
    tableData.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  try {
    const params = { inspection_type: activeTab.value }
    const res = await qualityApi.stats(params)
    Object.assign(stats, res)
  } catch (error) {
    console.error('Fetch stats failed:', error)
  }
}

const handleTabChange = () => {
  pagination.page = 1
  fetchData()
  fetchStats()
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.result = ''
  searchForm.dateRange = null
  handleSearch()
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

const addInspectionItem = () => {
  createForm.items.push({ item_name: '', standard: '', actual_value: '', is_pass: 'yes' })
}

const resetCreateForm = () => {
  createForm.inspection_type = 'iqc'
  createForm.part_code = ''
  createForm.part_name = ''
  createForm.batch_no = ''
  createForm.quantity = 1
  createForm.sample_size = 0
  createForm.items = []
  createForm.remark = ''
}

const handleCreate = () => {
  resetCreateForm()
  createVisible.value = true
}

const handleCreateSubmit = async () => {
  const valid = await createFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await qualityApi.create(createForm)
    ElMessage.success('检验单已创建')
    createVisible.value = false
    fetchData()
    fetchStats()
  } catch (error) {
    console.error('Create failed:', error)
    ElMessage.error(error.message || '创建失败')
  } finally {
    submitting.value = false
  }
}

const handleView = async (row) => {
  try {
    const res = await qualityApi.detail(row.id)
    currentRecord.value = res
    detailVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
    ElMessage.error('获取详情失败')
  }
}

const handleStart = async (row) => {
  try {
    await qualityApi.start(row.id)
    ElMessage.success('检验已开始')
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

const handleSubmit = (row) => {
  currentRecord.value = row
  submitForm.result = 'pass'
  submitForm.defective_qty = 0
  submitForm.remark = ''
  submitVisible.value = true
}

const handleSubmitFromDetail = () => {
  submitForm.result = currentRecord.value.result || 'pass'
  submitForm.defective_qty = currentRecord.value.defective_qty || 0
  submitForm.remark = ''
  submitVisible.value = true
}

const handleSubmitConfirm = async () => {
  submitting.value = true
  try {
    await qualityApi.submit({
      id: currentRecord.value.id,
      result: submitForm.result,
      defective_qty: submitForm.defective_qty,
      remark: submitForm.remark
    })
    ElMessage.success('检验结果已提交')
    submitVisible.value = false
    detailVisible.value = false
    fetchData()
    fetchStats()
  } catch (error) {
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchStats()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-card {
  text-align: center;
}

.inspection-item {
  padding: 10px;
  margin-bottom: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}
</style>
