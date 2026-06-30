<template>
  <div class="page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>失物招领管理</span>
          <el-button type="primary" @click="openCreate">发布信息</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form" @submit.prevent="handleSearch">
        <el-form-item label="类型">
          <el-select v-model="query.item_type" placeholder="全部" clearable style="width: 120px" @change="handleSearch">
            <el-option v-for="o in LOST_FOUND_TYPE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width: 120px" @change="handleSearch">
            <el-option v-for="o in LOST_FOUND_STATUS_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="物品 / 地点 / 描述" clearable @clear="handleSearch" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column prop="title" label="物品" min-width="120" />
        <el-table-column prop="item_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="lostFoundTypeTag(row.item_type)" size="small">{{ lostFoundTypeLabel(row.item_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="地点" min-width="120" show-overflow-tooltip />
        <el-table-column prop="event_time" label="时间" width="170">
          <template #default="{ row }">{{ formatTime(row.event_time) }}</template>
        </el-table-column>
        <el-table-column prop="contact" label="联系方式" width="120" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="lostFoundStatusType(row.status)" size="small">{{ lostFoundStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="row.status === 'active'" link type="success" @click="handleStatus(row, 'claimed')">已认领</el-button>
            <el-button v-if="row.status === 'active'" link type="warning" @click="handleStatus(row, 'offline')">下架</el-button>
            <el-button v-if="row.status === 'offline'" link type="success" @click="handleStatus(row, 'active')">上架</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑信息' : '发布信息'" width="520px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="类型" prop="item_type">
          <el-radio-group v-model="form.item_type">
            <el-radio v-for="o in LOST_FOUND_TYPE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="物品名称" prop="title">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="地点" prop="location">
          <el-input v-model="form.location" placeholder="丢失或拾取地点" />
        </el-form-item>
        <el-form-item label="时间" prop="event_time">
          <el-date-picker v-model="form.event_time" type="datetime" placeholder="选择时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="联系方式" prop="contact">
          <el-input v-model="form.contact" placeholder="电话或微信等" />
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
import {
  LOST_FOUND_STATUS_OPTIONS,
  LOST_FOUND_TYPE_OPTIONS,
  createLostFoundApi,
  deleteLostFoundApi,
  getLostFoundListApi,
  lostFoundStatusLabel,
  lostFoundStatusType,
  lostFoundTypeLabel,
  lostFoundTypeTag,
  updateLostFoundApi,
  updateLostFoundStatusApi,
} from '@/api/lostFound'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref()
const query = reactive({ page: 1, page_size: 20, keyword: '', item_type: '', status: '' })
const form = reactive({
  item_type: 'found',
  title: '',
  description: '',
  location: '',
  event_time: null,
  contact: '',
})
const rules = {
  item_type: [{ required: true, message: '请选择类型', trigger: 'change' }],
  title: [{ required: true, message: '请输入物品名称', trigger: 'blur' }],
  description: [{ required: true, min: 5, message: '描述至少5字', trigger: 'blur' }],
  location: [{ required: true, message: '请输入地点', trigger: 'blur' }],
  event_time: [{ required: true, message: '请选择时间', trigger: 'change' }],
  contact: [{ required: true, message: '请输入联系方式', trigger: 'blur' }],
}

function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

function resetForm() {
  form.item_type = 'found'
  form.title = ''
  form.description = ''
  form.location = ''
  form.event_time = null
  form.contact = ''
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getLostFoundListApi({
      page: query.page,
      page_size: query.page_size,
      keyword: query.keyword || undefined,
      item_type: query.item_type || undefined,
      status: query.status || undefined,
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
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  editId.value = row.id
  form.item_type = row.item_type
  form.title = row.title
  form.description = row.description
  form.location = row.location
  form.event_time = new Date(row.event_time)
  form.contact = row.contact
  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = {
      ...form,
      event_time: new Date(form.event_time).toISOString(),
    }
    if (isEdit.value) {
      await updateLostFoundApi(editId.value, payload)
      ElMessage.success('更新成功')
    } else {
      await createLostFoundApi(payload)
      ElMessage.success('发布成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

async function handleStatus(row, status) {
  const label = lostFoundStatusLabel(status)
  await ElMessageBox.confirm(`确定将「${row.title}」标记为「${label}」吗？`, '确认', { type: 'warning' })
  await updateLostFoundStatusApi(row.id, status)
  ElMessage.success('状态已更新')
  fetchList()
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除「${row.title}」吗？`, '确认', { type: 'warning' })
  await deleteLostFoundApi(row.id)
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
