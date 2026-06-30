<template>
  <div class="page">
    <el-card>
      <template #header>
        <span>调换宿舍审批</span>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width: 120px" @change="handleSearch">
            <el-option label="待审核" value="pending" />
            <el-option label="已完成" value="completed" />
            <el-option label="已驳回" value="rejected" />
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
        <el-table-column label="原宿舍" min-width="130">
          <template #default="{ row }">
            {{ formatDorm(row.from_building_name, row.from_floor, row.from_room_no, row.from_bed_no) }}
          </template>
        </el-table-column>
        <el-table-column label="目标宿舍" min-width="130">
          <template #default="{ row }">
            {{ row.target_building_name }} {{ row.target_floor }}层 {{ row.target_room_no }} · {{ row.target_bed_no }}号床
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="原因" min-width="140" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <template v-if="row.status === 'pending'">
              <el-button link type="success" @click="handleApprove(row)">通过</el-button>
              <el-button link type="danger" @click="openReject(row)">驳回</el-button>
            </template>
            <span v-else class="text-muted">已处理</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="rejectVisible" title="驳回申请" width="420px" destroy-on-close>
      <p class="reject-tip">驳回 {{ rejectTarget?.student_name }} 的调换申请</p>
      <el-form ref="rejectFormRef" :model="rejectForm" :rules="rejectRules">
        <el-form-item prop="reject_reason">
          <el-input v-model="rejectForm.reject_reason" type="textarea" rows="3" placeholder="请填写驳回原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleReject">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { approveSwapApi, getSwapsApi, rejectSwapApi } from '@/api/swaps'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const rejectVisible = ref(false)
const rejectTarget = ref(null)
const rejectFormRef = ref()
const rejectForm = reactive({ reject_reason: '' })
const rejectRules = { reject_reason: [{ required: true, min: 2, message: '请填写驳回原因', trigger: 'blur' }] }
const query = reactive({ page: 1, page_size: 20, status: 'pending', keyword: '' })

function statusLabel(s) {
  return { pending: '待审核', approved: '已通过', rejected: '已驳回', completed: '已完成' }[s] || s
}
function statusType(s) {
  return { pending: 'warning', approved: 'success', rejected: 'danger', completed: 'success' }[s] || 'info'
}
function formatDorm(b, f, r, bed) {
  if (!b) return '—'
  return `${b} ${f}层 ${r} · ${bed}号床`
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getSwapsApi({
      page: query.page,
      page_size: query.page_size,
      status: query.status || undefined,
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

async function handleApprove(row) {
  await ElMessageBox.confirm(`确定通过 ${row.student_name} 的调换申请吗？通过后将自动调整宿舍。`, '确认', { type: 'warning' })
  await approveSwapApi(row.id)
  ElMessage.success('已通过并完成宿舍调整')
  fetchList()
}

function openReject(row) {
  rejectTarget.value = row
  rejectForm.reject_reason = ''
  rejectVisible.value = true
}

async function handleReject() {
  await rejectFormRef.value.validate()
  submitting.value = true
  try {
    await rejectSwapApi(rejectTarget.value.id, rejectForm.reject_reason)
    ElMessage.success('已驳回')
    rejectVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

onMounted(fetchList)
</script>

<style scoped>
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.reject-tip { margin: 0 0 12px; color: #606266; }
.text-muted { color: #c0c4cc; font-size: 13px; }
</style>
