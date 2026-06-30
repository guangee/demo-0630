<template>
  <div class="page">
    <el-card class="form-card">
      <template #header>
        <span>提交报修</span>
      </template>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="所在宿舍">
          <span v-if="currentDorm">
            {{ currentDorm.building_name }} {{ currentDorm.floor }}层 {{ currentDorm.room_no }} · {{ currentDorm.bed_no }}号床
          </span>
          <el-select
            v-else
            v-model="form.room_id"
            filterable
            placeholder="请选择报修房间"
            style="width: 100%"
          >
            <el-option
              v-for="r in rooms"
              :key="r.id"
              :label="`${r.building_name} ${r.floor}层 ${r.room_no}`"
              :value="r.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="故障类型" prop="fault_type">
          <el-select v-model="form.fault_type" placeholder="请选择" style="width: 100%">
            <el-option v-for="o in FAULT_TYPE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="故障描述" prop="description">
          <el-input v-model="form.description" type="textarea" rows="4" placeholder="请详细描述故障情况（至少5字）" />
        </el-form-item>
        <el-form-item label="故障图片">
          <div class="upload-area">
            <el-upload
              :show-file-list="false"
              accept="image/*"
              :http-request="handleUpload"
              :disabled="uploading"
            >
              <el-button :loading="uploading">选择图片上传</el-button>
            </el-upload>
            <el-image
              v-if="form.image_url"
              :src="form.image_url"
              fit="cover"
              class="preview-image"
              :preview-src-list="[form.image_url]"
            />
            <el-button v-if="form.image_url" link type="danger" @click="form.image_url = ''">移除</el-button>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">提交报修</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 16px">
      <template #header>
        <span>我的报修记录</span>
      </template>
      <el-table v-loading="loading" :data="list" stripe border>
        <el-table-column label="宿舍" min-width="140">
          <template #default="{ row }">
            {{ formatDorm(row.building_name, row.floor, row.room_no, row.bed_no) }}
          </template>
        </el-table-column>
        <el-table-column prop="fault_type" label="类型" width="90">
          <template #default="{ row }">{{ faultTypeLabel(row.fault_type) }}</template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="160" show-overflow-tooltip />
        <el-table-column label="图片" width="70">
          <template #default="{ row }">
            <el-image
              v-if="row.image_url"
              :src="row.image_url"
              fit="cover"
              class="table-thumb"
              :preview-src-list="[row.image_url]"
            />
            <span v-else>—</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="repairStatusType(row.status)" size="small">{{ repairStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="admin_note" label="处理备注" min-width="120">
          <template #default="{ row }">{{ row.admin_note || '—' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="提交时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getMyDormApi } from '@/api/dorms'
import { getRoomsApi } from '@/api/rooms'
import {
  FAULT_TYPE_OPTIONS,
  createRepairApi,
  faultTypeLabel,
  getMyRepairsApi,
  repairStatusLabel,
  repairStatusType,
} from '@/api/repairs'
import { uploadImageApi } from '@/api/uploads'

const loading = ref(false)
const submitting = ref(false)
const uploading = ref(false)
const list = ref([])
const rooms = ref([])
const currentDorm = ref(null)
const formRef = ref()
const form = reactive({ fault_type: '', description: '', room_id: null, image_url: '' })
const rules = {
  fault_type: [{ required: true, message: '请选择故障类型', trigger: 'change' }],
  description: [{ required: true, min: 5, message: '描述至少5个字', trigger: 'blur' }],
  room_id: [{
    validator: (_rule, value, callback) => {
      if (!currentDorm.value && !value) callback(new Error('请选择报修房间'))
      else callback()
    },
    trigger: 'change',
  }],
}

function formatDorm(b, f, r, bed) {
  if (!b) return '—'
  const bedText = bed ? ` · ${bed}号床` : ''
  return `${b} ${f}层 ${r}${bedText}`
}
function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function loadData() {
  loading.value = true
  try {
    const [dormRes, repairRes] = await Promise.all([getMyDormApi(), getMyRepairsApi()])
    currentDorm.value = dormRes.data
    list.value = repairRes.data
    if (!currentDorm.value) {
      const roomRes = await getRoomsApi({ page: 1, page_size: 100 })
      rooms.value = roomRes.data.items
    }
  } finally {
    loading.value = false
  }
}

async function handleUpload({ file }) {
  uploading.value = true
  try {
    const res = await uploadImageApi(file)
    form.image_url = res.data.url
    ElMessage.success('图片上传成功')
  } finally {
    uploading.value = false
  }
}

async function handleSubmit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = {
      fault_type: form.fault_type,
      description: form.description,
      image_url: form.image_url || undefined,
      room_id: currentDorm.value ? undefined : form.room_id,
    }
    await createRepairApi(payload)
    ElMessage.success('报修已提交')
    form.description = ''
    form.image_url = ''
    await loadData()
  } finally {
    submitting.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.upload-area {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.preview-image {
  width: 80px;
  height: 80px;
  border-radius: 4px;
}
.table-thumb {
  width: 40px;
  height: 40px;
  border-radius: 4px;
}
</style>
