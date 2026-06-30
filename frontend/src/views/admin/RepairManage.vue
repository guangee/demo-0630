<template>
  <div class="page">
    <el-card>
      <template #header>
        <span>报修工单管理</span>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width: 120px" @change="handleSearch">
            <el-option v-for="o in REPAIR_STATUS_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="楼栋">
          <el-select v-model="query.building_id" placeholder="全部" clearable style="width: 140px" @change="handleSearch">
            <el-option v-for="b in buildings" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="姓名 / 学号" clearable @clear="handleSearch" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column prop="student_name" label="姓名" width="100" />
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column label="宿舍" min-width="130">
          <template #default="{ row }">
            {{ formatDorm(row.building_name, row.floor, row.room_no, row.bed_no) }}
          </template>
        </el-table-column>
        <el-table-column prop="fault_type" label="类型" width="90">
          <template #default="{ row }">{{ faultTypeLabel(row.fault_type) }}</template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="140" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="repairStatusType(row.status)" size="small">{{ repairStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="提交时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openHandle(row)">处理</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" title="处理报修工单" width="480px" destroy-on-close>
      <el-descriptions v-if="current" :column="1" border size="small" class="detail">
        <el-descriptions-item label="学生">{{ current.student_name }}（{{ current.student_no }}）</el-descriptions-item>
        <el-descriptions-item label="宿舍">{{ formatDorm(current.building_name, current.floor, current.room_no, current.bed_no) }}</el-descriptions-item>
        <el-descriptions-item label="类型">{{ faultTypeLabel(current.fault_type) }}</el-descriptions-item>
        <el-descriptions-item label="描述">{{ current.description }}</el-descriptions-item>
        <el-descriptions-item v-if="current.image_url" label="图片">
          <el-image :src="current.image_url" fit="cover" style="width: 120px; height: 120px" :preview-src-list="[current.image_url]" />
        </el-descriptions-item>
      </el-descriptions>
      <el-form ref="formRef" :model="handleForm" :rules="handleRules" label-width="90px" style="margin-top: 16px">
        <el-form-item label="状态" prop="status">
          <el-select v-model="handleForm.status" style="width: 100%">
            <el-option v-for="o in nextStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理备注">
          <el-input v-model="handleForm.admin_note" type="textarea" rows="3" placeholder="填写处理结果或备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getBuildingsApi } from '@/api/buildings'
import {
  REPAIR_STATUS_OPTIONS,
  faultTypeLabel,
  getRepairsApi,
  repairStatusLabel,
  repairStatusType,
  updateRepairApi,
} from '@/api/repairs'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const buildings = ref([])
const dialogVisible = ref(false)
const current = ref(null)
const formRef = ref()
const handleForm = reactive({ status: '', admin_note: '' })
const handleRules = { status: [{ required: true, message: '请选择状态', trigger: 'change' }] }
const query = reactive({ page: 1, page_size: 20, status: 'pending', building_id: null, keyword: '' })

const STATUS_NEXT = {
  pending: ['pending', 'in_progress', 'completed', 'closed'],
  in_progress: ['in_progress', 'completed', 'closed'],
  completed: ['completed', 'closed'],
  closed: ['closed'],
}

const nextStatusOptions = computed(() => {
  const allowed = STATUS_NEXT[current.value?.status] || REPAIR_STATUS_OPTIONS.map((o) => o.value)
  return REPAIR_STATUS_OPTIONS.filter((o) => allowed.includes(o.value))
})

function formatDorm(b, f, r, bed) {
  if (!b) return '—'
  const bedText = bed ? ` · ${bed}号床` : ''
  return `${b} ${f}层 ${r}${bedText}`
}
function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getRepairsApi({
      page: query.page,
      page_size: query.page_size,
      status: query.status || undefined,
      building_id: query.building_id || undefined,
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

function openHandle(row) {
  current.value = row
  handleForm.status = row.status
  handleForm.admin_note = row.admin_note || ''
  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    await updateRepairApi(current.value.id, {
      status: handleForm.status,
      admin_note: handleForm.admin_note || undefined,
    })
    ElMessage.success('工单已更新')
    dialogVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  const res = await getBuildingsApi({ page: 1, page_size: 100 })
  buildings.value = res.data.items
  fetchList()
})
</script>

<style scoped>
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.detail { margin-bottom: 8px; }
</style>
