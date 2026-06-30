<template>
  <div class="page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>宿舍分配</span>
          <el-button type="primary" @click="openCreate">分配宿舍</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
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
        <el-table-column prop="building_name" label="楼栋" width="110" />
        <el-table-column prop="floor" label="楼层" width="70" />
        <el-table-column prop="room_no" label="房间" width="80" />
        <el-table-column prop="bed_no" label="床位" width="70" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">调整</el-button>
            <el-button link type="danger" @click="handleRevoke(row)">撤销</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '调整宿舍' : '分配宿舍'" width="520px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item v-if="!isEdit" label="学生" prop="student_profile_id">
          <el-select v-model="form.student_profile_id" filterable placeholder="选择学生" style="width: 100%">
            <el-option
              v-for="s in students"
              :key="s.id"
              :label="`${s.full_name} (${s.student_no})`"
              :value="s.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="房间" prop="room_id">
          <el-select v-model="form.room_id" filterable placeholder="选择房间" style="width: 100%" @change="onRoomChange">
            <el-option
              v-for="r in rooms"
              :key="r.id"
              :label="`${r.building_name} ${r.floor}层 ${r.room_no} (空${r.free_beds})`"
              :value="r.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="床位号" prop="bed_no">
          <el-input-number v-model="form.bed_no" :min="1" :max="selectedRoom?.bed_count || 20" style="width: 100%" />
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
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAllBuildingsApi } from '@/api/buildings'
import { createAssignmentApi, deleteAssignmentApi, getAssignmentsApi, updateAssignmentApi } from '@/api/dorms'
import { getRoomsApi } from '@/api/rooms'
import { getStudentsApi } from '@/api/students'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const buildings = ref([])
const students = ref([])
const rooms = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref()
const query = reactive({ page: 1, page_size: 20, building_id: null, keyword: '' })
const form = reactive({ student_profile_id: null, room_id: null, bed_no: 1 })
const rules = {
  student_profile_id: [{ required: true, message: '请选择学生', trigger: 'change' }],
  room_id: [{ required: true, message: '请选择房间', trigger: 'change' }],
  bed_no: [{ required: true, message: '请输入床位号', trigger: 'blur' }],
}

const selectedRoom = computed(() => rooms.value.find((r) => r.id === form.room_id))

async function loadOptions() {
  const [bRes, sRes, rRes] = await Promise.all([
    getAllBuildingsApi(),
    getStudentsApi({ page: 1, page_size: 100 }),
    getRoomsApi({ page: 1, page_size: 100, has_free_bed: true }),
  ])
  buildings.value = bRes.data.items
  students.value = sRes.data.items
  rooms.value = rRes.data.items
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getAssignmentsApi({
      page: query.page,
      page_size: query.page_size,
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

function onRoomChange() {
  form.bed_no = 1
}

function openCreate() {
  isEdit.value = false
  editId.value = null
  Object.assign(form, { student_profile_id: null, room_id: null, bed_no: 1 })
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, { room_id: row.room_id, bed_no: row.bed_no })
  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    if (isEdit.value) {
      await updateAssignmentApi(editId.value, { room_id: form.room_id, bed_no: form.bed_no })
      ElMessage.success('调整成功')
    } else {
      await createAssignmentApi({ ...form })
      ElMessage.success('分配成功')
    }
    dialogVisible.value = false
    fetchList()
    const rRes = await getRoomsApi({ page: 1, page_size: 100, has_free_bed: true })
    rooms.value = rRes.data.items
  } finally {
    submitting.value = false
  }
}

async function handleRevoke(row) {
  await ElMessageBox.confirm(`确定撤销 ${row.student_name} 的宿舍分配吗？`, '提示', { type: 'warning' })
  await deleteAssignmentApi(row.id)
  ElMessage.success('已撤销')
  fetchList()
}

onMounted(async () => {
  await loadOptions()
  await fetchList()
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
