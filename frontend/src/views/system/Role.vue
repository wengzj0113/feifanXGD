<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">角色管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新增角色
      </el-button>
    </div>

    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="role_code" label="角色代码" width="150" />
        <el-table-column prop="role_name" label="角色名称" width="150" />
        <el-table-column prop="role_type" label="类型" width="100">
          <template #default="{ row }">
            {{ row.role_type === 'system' ? '系统' : '自定义' }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="角色代码" prop="roleCode">
          <el-input v-model="form.roleCode" :disabled="!!form.id" />
        </el-form-item>
        <el-form-item label="角色名称" prop="roleName">
          <el-input v-model="form.roleName" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="权限">
          <el-checkbox-group v-model="form.permissions">
            <el-checkbox label="custom_demand.view">查看定制需求</el-checkbox>
            <el-checkbox label="custom_demand.create">创建定制需求</el-checkbox>
            <el-checkbox label="custom_demand.edit">编辑定制需求</el-checkbox>
            <el-checkbox label="work_order.view">查看工单</el-checkbox>
            <el-checkbox label="work_order.create">创建工单</el-checkbox>
            <el-checkbox label="work_order.edit">编辑工单</el-checkbox>
            <el-checkbox label="part.view">查看部件</el-checkbox>
            <el-checkbox label="part.manage">管理部件</el-checkbox>
            <el-checkbox label="debug.view">查看调试记录</el-checkbox>
            <el-checkbox label="debug.manage">管理调试</el-checkbox>
            <el-checkbox label="trace.view">设备追溯</el-checkbox>
            <el-checkbox label="report.view">查看报表</el-checkbox>
            <el-checkbox label="system.manage">系统管理</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { systemApi } from '@/api/system'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增角色')
const formRef = ref()
const form = reactive({
  id: null,
  roleCode: '',
  roleName: '',
  remark: '',
  permissions: []
})

const rules = {
  roleCode: [{ required: true, message: '请输入角色代码', trigger: 'blur' }],
  roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await systemApi.roleList()
    tableData.value = res.list || []
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

const handleCreate = () => {
  form.id = null
  form.roleCode = ''
  form.roleName = ''
  form.remark = ''
  form.permissions = []
  dialogTitle.value = '新增角色'
  dialogVisible.value = true
}

const handleEdit = async (row) => {
  try {
    const res = await systemApi.roleDetail(row.id)
    form.id = res.id
    form.roleCode = res.role_code
    form.roleName = res.role_name
    form.remark = res.remark || ''
    form.permissions = res.permissions || []
    dialogTitle.value = '编辑角色'
    dialogVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    if (form.id) {
      await systemApi.roleUpdate({
        id: form.id,
        role_name: form.roleName,
        permissions: form.permissions,
        remark: form.remark
      })
      ElMessage.success('更新成功')
    } else {
      await systemApi.roleCreate({
        role_code: form.roleCode,
        role_name: form.roleName,
        permissions: form.permissions,
        remark: form.remark
      })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Submit failed:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除角色"${row.roleName}"吗？`, '提示', {
      type: 'warning'
    })
    await systemApi.roleDelete(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>
