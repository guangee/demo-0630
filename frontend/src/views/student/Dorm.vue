<template>
  <el-card v-loading="loading">
    <template #header>
      <span>我的宿舍</span>
    </template>

    <el-empty v-if="!loading && !dorm" description="暂未分配宿舍" />

    <el-descriptions v-else-if="dorm" :column="1" border>
      <el-descriptions-item label="宿舍楼">{{ dorm.building_name }}</el-descriptions-item>
      <el-descriptions-item label="楼层">{{ dorm.floor }} 层</el-descriptions-item>
      <el-descriptions-item label="房间号">{{ dorm.room_no }}</el-descriptions-item>
      <el-descriptions-item label="床位号">{{ dorm.bed_no }} 号床</el-descriptions-item>
      <el-descriptions-item label="房间床位数">{{ dorm.bed_count }} 人/间</el-descriptions-item>
      <el-descriptions-item label="宿舍类型">
        {{ dorm.gender_limit === 'male' ? '男生宿舍' : '女生宿舍' }}
      </el-descriptions-item>
      <el-descriptions-item label="入住时间">{{ formatTime(dorm.assigned_at) }}</el-descriptions-item>
    </el-descriptions>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getMyDormApi } from '@/api/dorms'

const loading = ref(false)
const dorm = ref(null)

function formatTime(value) {
  if (!value) return '—'
  return new Date(value).toLocaleString('zh-CN')
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await getMyDormApi()
    dorm.value = res.data
  } finally {
    loading.value = false
  }
})
</script>
