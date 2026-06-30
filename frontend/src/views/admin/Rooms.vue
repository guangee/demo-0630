<template>
  <div class="page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>房间管理</span>
          <el-button type="primary" @click="openCreate">新建房间</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form" @submit.prevent="handleSearch">
        <el-form-item label="楼栋">
          <el-select v-model="query.building_id" placeholder="全部" clearable style="width: 140px" @change="handleSearch">
            <el-option v-for="b in buildings" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="楼层">
          <el-input-number v-model="query.floor" :min="1" :max="99" controls-position="right" @change="handleSearch" />
        </el-form-item>
        <el-form-item label="空床位">
          <el-select v-model="query.has_free_bed" placeholder="全部" clearable style="width: 100px" @change="handleSearch">
            <el-option label="有空床" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column prop="building_name" label="楼栋" width="110" />
        <el-table-column prop="floor" label="楼层" width="70" />
        <el-table-column prop="room_no" label="房间号" width="90" />
        <el-table-column prop="bed_count" label="床位数" width="80" />
        <el-table-column prop="occupied_count" label="已入住" width="80" />
        <el-table-column prop="free_beds" label="空床位" width="80" />
        <el-table-column prop="gender_limit" label="性别限制" width="90">
          <template #default="{ row }">{{ row.gender_limit === 'male' ? '男生' : '女生' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑房间' : '新建房间'" width="480px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="楼栋" prop="building_id">
          <el-select v-model="form.building_id" :disabled="isEdit" style="width: 100%">
            <el-option v-for="b in buildings" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="楼层" prop="floor">
          <el-input-number v-model="form.floor" :min="1" :max="99" style="width: 100%" />
        </el-form-item>
        <el-form-item label="房间号" prop="room_no">
          <el-input v-model="form.room_no" />
        </el-form-item>
        <el-form-item label="床位数" prop="bed_count">
          <el-input-number v-model="form.bed_count" :min="1" :max="20" style="width: 100%" />
        </el-form-item>
        <el-form-item label="性别限制" prop="gender_limit">
          <el-radio-group v-model="form.gender_limit">
            <el-radio value="male">男生</el-radio>
            <el-radio value="female">女生</el-radio>
          </el-radio-group>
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
import { getAllBuildingsApi } from '@/api/buildings'
import { createRoomApi, deleteRoomApi, getRoomsApi, updateRoomApi } from '@/api/rooms'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const buildings = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref()
const query = reactive({ page: 1, page_size: 20, building_id: null, floor: null, has_free_bed: null })
const form = reactive({ building_id: null, floor: 1, room_no: '', bed_count: 4, gender_limit: 'male' })
const rules = {
  building_id: [{ required: true, message: '请选择楼栋', trigger: 'change' }],
  floor: [{ required: true, message: '请输入楼层', trigger: 'blur' }],
  room_no: [{ required: true, message: '请输入房间号', trigger: 'blur' }],
  bed_count: [{ required: true, message: '请输入床位数', trigger: 'blur' }],
}

async function loadBuildings() {
  const res = await getAllBuildingsApi()
  buildings.value = res.data.items
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: query.page,
      page_size: query.page_size,
      building_id: query.building_id || undefined,
      floor: query.floor || undefined,
      has_free_bed: query.has_free_bed || undefined,
    }
    const res = await getRoomsApi(params)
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
  Object.assign(form, { building_id: buildings.value[0]?.id || null, floor: 1, room_no: '', bed_count: 4, gender_limit: 'male' })
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    building_id: row.building_id,
    floor: row.floor,
    room_no: row.room_no,
    bed_count: row.bed_count,
    gender_limit: row.gender_limit,
  })
  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    if (isEdit.value) {
      await updateRoomApi(editId.value, {
        floor: form.floor,
        room_no: form.room_no,
        bed_count: form.bed_count,
        gender_limit: form.gender_limit,
      })
    } else {
      await createRoomApi({ ...form })
    }
    ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
    dialogVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除房间 ${row.room_no} 吗？`, '提示', { type: 'warning' })
  await deleteRoomApi(row.id)
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(async () => {
  await loadBuildings()
  await fetchList()
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
