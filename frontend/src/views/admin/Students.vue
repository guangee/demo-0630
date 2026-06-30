<template>
  <div class="students-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>学生管理</span>
          <el-button type="primary" @click="openCreate">新建学生</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form" @submit.prevent="handleSearch">
        <el-form-item label="班级">
          <el-select v-model="query.class_id" placeholder="全部" clearable style="width: 180px" @change="handleSearch">
            <el-option v-for="c in classOptions" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="用户名 / 姓名 / 学号" clearable @clear="handleSearch" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column prop="student_no" label="学号" min-width="120" />
        <el-table-column prop="full_name" label="姓名" min-width="100" />
        <el-table-column prop="username" label="用户名" min-width="110" />
        <el-table-column prop="gender" label="性别" width="80">
          <template #default="{ row }">{{ genderLabel(row.gender) }}</template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" min-width="120">
          <template #default="{ row }">{{ row.phone || '—' }}</template>
        </el-table-column>
        <el-table-column prop="class_name" label="班级" min-width="120">
          <template #default="{ row }">{{ row.class_name || '—' }}</template>
        </el-table-column>
        <el-table-column prop="major" label="专业" min-width="100">
          <template #default="{ row }">{{ row.major || '—' }}</template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @current-change="fetchList"
          @size-change="handleSearch"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑学生' : '新建学生'" width="520px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        <el-form-item label="姓名" prop="full_name">
          <el-input v-model="form.full_name" />
        </el-form-item>
        <el-form-item label="学号" prop="student_no">
          <el-input v-model="form.student_no" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-radio-group v-model="form.gender">
            <el-radio value="male">男</el-radio>
            <el-radio value="female">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="班级" prop="class_id">
          <el-select v-model="form.class_id" placeholder="请选择班级" clearable style="width: 100%">
            <el-option v-for="c in classOptions" :key="c.id" :label="`${c.name} (${c.grade})`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="isEdit" label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAllClassesApi } from '@/api/classes'
import { createStudentApi, deleteStudentApi, getStudentsApi, updateStudentApi } from '@/api/students'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const classOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref()

const query = reactive({ page: 1, page_size: 20, class_id: null, keyword: '' })
const form = reactive({
  username: '',
  password: '',
  full_name: '',
  student_no: '',
  gender: 'male',
  phone: '',
  class_id: null,
  is_active: true,
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, min: 6, message: '密码至少 6 位', trigger: 'blur' }],
  full_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  student_no: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
}

function genderLabel(gender) {
  if (gender === 'male') return '男'
  if (gender === 'female') return '女'
  return '—'
}

async function loadClasses() {
  const res = await getAllClassesApi()
  classOptions.value = res.data.items
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getStudentsApi({
      page: query.page,
      page_size: query.page_size,
      class_id: query.class_id || undefined,
      keyword: query.keyword || undefined,
    })
    list.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  query.page = 1
  fetchList()
}

function openCreate() {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    username: '',
    password: '',
    full_name: '',
    student_no: '',
    gender: 'male',
    phone: '',
    class_id: null,
    is_active: true,
  })
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    username: row.username,
    full_name: row.full_name || '',
    student_no: row.student_no || '',
    gender: row.gender || 'male',
    phone: row.phone || '',
    class_id: row.class_id,
    is_active: row.is_active,
  })
  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    if (isEdit.value) {
      await updateStudentApi(editId.value, {
        full_name: form.full_name,
        student_no: form.student_no,
        gender: form.gender,
        phone: form.phone || null,
        class_id: form.class_id,
        is_active: form.is_active,
      })
      ElMessage.success('更新成功')
    } else {
      await createStudentApi({
        username: form.username,
        password: form.password,
        full_name: form.full_name,
        student_no: form.student_no,
        gender: form.gender,
        phone: form.phone || null,
        class_id: form.class_id,
      })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除学生「${row.full_name}」吗？`, '提示', { type: 'warning' })
  await deleteStudentApi(row.id)
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(async () => {
  await loadClasses()
  await fetchList()
})
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.search-form {
  margin-bottom: 16px;
}

.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
