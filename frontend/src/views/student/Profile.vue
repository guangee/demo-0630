<template>
  <el-card v-loading="loading">
    <template #header>
      <span>个人资料</span>
    </template>

    <el-descriptions v-if="profile" :column="1" border>
      <el-descriptions-item label="用户名">{{ profile.username }}</el-descriptions-item>
      <el-descriptions-item label="姓名">{{ profile.full_name || '—' }}</el-descriptions-item>
      <el-descriptions-item label="学号">{{ profile.student_no || '—' }}</el-descriptions-item>
      <el-descriptions-item label="性别">{{ genderLabel(profile.gender) }}</el-descriptions-item>
      <el-descriptions-item label="手机号">{{ profile.phone || '—' }}</el-descriptions-item>
      <el-descriptions-item label="班级">{{ profile.class_name || '—' }}</el-descriptions-item>
      <el-descriptions-item label="年级">{{ profile.grade || '—' }}</el-descriptions-item>
      <el-descriptions-item label="专业">{{ profile.major || '—' }}</el-descriptions-item>
      <el-descriptions-item label="院系">{{ profile.department || '—' }}</el-descriptions-item>
      <el-descriptions-item label="账号状态">
        <el-tag :type="profile.is_active ? 'success' : 'info'" size="small">
          {{ profile.is_active ? '正常' : '已禁用' }}
        </el-tag>
      </el-descriptions-item>
    </el-descriptions>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getMyProfileApi } from '@/api/students'

const loading = ref(false)
const profile = ref(null)

function genderLabel(gender) {
  if (gender === 'male') return '男'
  if (gender === 'female') return '女'
  return '—'
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await getMyProfileApi()
    profile.value = res.data
  } finally {
    loading.value = false
  }
})
</script>
