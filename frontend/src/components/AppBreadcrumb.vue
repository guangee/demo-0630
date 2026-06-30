<template>
  <el-breadcrumb separator="/" class="breadcrumb">
    <el-breadcrumb-item :to="homePath">首页</el-breadcrumb-item>
    <el-breadcrumb-item v-for="item in crumbs" :key="item.path">{{ item.title }}</el-breadcrumb-item>
  </el-breadcrumb>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const props = defineProps({
  role: {
    type: String,
    required: true,
    validator: (v) => ['admin', 'student'].includes(v),
  },
})

const route = useRoute()

const ADMIN_TITLES = {
  '/admin/classes': '班级管理',
  '/admin/students': '学生管理',
  '/admin/buildings': '宿舍楼',
  '/admin/rooms': '房间管理',
  '/admin/assignments': '宿舍分配',
  '/admin/floor-view': '楼层视图',
  '/admin/swap-review': '调换审批',
  '/admin/repairs': '报修管理',
  '/admin/lost-found': '失物招领',
  '/admin/reports': '数据统计',
  '/admin/users': '账号管理',
}

const STUDENT_TITLES = {
  '/student/profile': '个人资料',
  '/student/dorm': '我的宿舍',
  '/student/swap': '调换宿舍',
  '/student/repair': '故障报修',
  '/student/lost-found': '失物招领',
}

const homePath = computed(() => (props.role === 'admin' ? '/admin' : '/student'))

const crumbs = computed(() => {
  const map = props.role === 'admin' ? ADMIN_TITLES : STUDENT_TITLES
  const title = map[route.path]
  if (!title || route.path === homePath.value) return []
  return [{ path: route.path, title }]
})
</script>

<style scoped>
.breadcrumb {
  margin-bottom: 16px;
}
</style>
