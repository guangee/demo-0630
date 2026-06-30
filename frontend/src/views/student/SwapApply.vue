<template>
  <div class="page">
    <el-card class="form-card">
      <template #header>
        <span>提交调换申请</span>
      </template>

      <el-alert v-if="!currentDorm" type="warning" show-icon :closable="false" title="您尚未分配宿舍，无法申请调换" />

      <el-form v-else ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="当前宿舍">
          <span>{{ currentDorm.building_name }} {{ currentDorm.floor }}层 {{ currentDorm.room_no }} · {{ currentDorm.bed_no }}号床</span>
        </el-form-item>
        <el-form-item label="目标房间" prop="target_room_id">
          <el-select v-model="form.target_room_id" filterable placeholder="选择目标房间" style="width: 100%" @change="form.target_bed_no = 1">
            <el-option
              v-for="r in rooms"
              :key="r.id"
              :label="`${r.building_name} ${r.floor}层 ${r.room_no} (空${r.free_beds})`"
              :value="r.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="目标床位" prop="target_bed_no">
          <el-input-number v-model="form.target_bed_no" :min="1" :max="selectedRoom?.bed_count || 20" />
        </el-form-item>
        <el-form-item label="申请原因" prop="reason">
          <el-input v-model="form.reason" type="textarea" rows="4" placeholder="请说明调换原因（至少5字）" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">提交申请</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 16px">
      <template #header>
        <span>我的申请记录</span>
      </template>
      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column label="原宿舍" min-width="140">
          <template #default="{ row }">
            {{ formatDorm(row.from_building_name, row.from_floor, row.from_room_no, row.from_bed_no) }}
          </template>
        </el-table-column>
        <el-table-column label="目标宿舍" min-width="140">
          <template #default="{ row }">
            {{ row.target_building_name }} {{ row.target_floor }}层 {{ row.target_room_no }} · {{ row.target_bed_no }}号床
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="原因" min-width="160" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reject_reason" label="驳回原因" min-width="120">
          <template #default="{ row }">{{ row.reject_reason || '—' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getMyDormApi } from '@/api/dorms'
import { getRoomsApi } from '@/api/rooms'
import { createSwapApi, getMySwapsApi } from '@/api/swaps'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const rooms = ref([])
const currentDorm = ref(null)
const formRef = ref()
const form = reactive({ target_room_id: null, target_bed_no: 1, reason: '' })
const rules = {
  target_room_id: [{ required: true, message: '请选择目标房间', trigger: 'change' }],
  target_bed_no: [{ required: true, message: '请输入床位号', trigger: 'blur' }],
  reason: [{ required: true, min: 5, message: '原因至少5个字', trigger: 'blur' }],
}

const selectedRoom = computed(() => rooms.value.find((r) => r.id === form.target_room_id))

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
function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function loadData() {
  loading.value = true
  try {
    const [dormRes, swapRes, roomRes] = await Promise.all([
      getMyDormApi(),
      getMySwapsApi(),
      getRoomsApi({ page: 1, page_size: 100, has_free_bed: true }),
    ])
    currentDorm.value = dormRes.data
    list.value = swapRes.data
    rooms.value = roomRes.data.items
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    await createSwapApi({ ...form })
    ElMessage.success('申请已提交')
    form.reason = ''
    await loadData()
  } finally {
    submitting.value = false
  }
}

onMounted(loadData)
</script>
