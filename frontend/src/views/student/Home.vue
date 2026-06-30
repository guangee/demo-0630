<template>
  <div v-loading="loading" class="dashboard">
    <p class="welcome">
      欢迎，{{ userStore.user?.full_name || userStore.user?.username }}！
      <span v-if="userStore.user?.student_no" class="student-no">学号：{{ userStore.user.student_no }}</span>
    </p>

    <el-row :gutter="16">
      <el-col :xs="24" :md="12" :lg="8">
        <el-card class="panel-card">
          <template #header>
            <div class="card-header">
              <span>我的宿舍</span>
              <el-button link type="primary" @click="router.push('/student/dorm')">详情</el-button>
            </div>
          </template>
          <el-empty v-if="!myDorm" description="尚未分配宿舍">
            <el-button type="primary" size="small" @click="router.push('/student/profile')">完善资料</el-button>
          </el-empty>
          <div v-else class="dorm-summary">
            <p class="dorm-main">{{ myDorm.building_name }} · {{ myDorm.floor }}层 · {{ myDorm.room_no }}</p>
            <p class="dorm-sub">{{ myDorm.bed_no }} 号床 · 共 {{ myDorm.bed_count }} 床</p>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="12" :lg="8">
        <el-card class="panel-card">
          <template #header>
            <div class="card-header">
              <span>最近调换申请</span>
              <el-button link type="primary" @click="router.push('/student/swap')">去申请</el-button>
            </div>
          </template>
          <el-empty v-if="!recentSwaps.length" description="暂无调换申请" />
          <ul v-else class="mini-list">
            <li v-for="item in recentSwaps" :key="item.id">
              <el-tag :type="swapStatusType(item.status)" size="small">{{ swapStatusLabel(item.status) }}</el-tag>
              <span class="mini-text">{{ item.reason }}</span>
            </li>
          </ul>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="12" :lg="8">
        <el-card class="panel-card">
          <template #header>
            <div class="card-header">
              <span>最近报修</span>
              <el-button link type="primary" @click="router.push('/student/repair')">去报修</el-button>
            </div>
          </template>
          <el-empty v-if="!recentRepairs.length" description="暂无报修记录" />
          <ul v-else class="mini-list">
            <li v-for="item in recentRepairs" :key="item.id">
              <el-tag :type="repairStatusType(item.status)" size="small">{{ repairStatusLabel(item.status) }}</el-tag>
              <span class="mini-text">{{ item.description }}</span>
            </li>
          </ul>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 16px">
      <template #header>
        <div class="card-header">
          <span>最新失物招领</span>
          <el-button link type="primary" @click="router.push('/student/lost-found')">查看更多</el-button>
        </div>
      </template>
      <el-empty v-if="!latestLostFound.length" description="暂无失物招领信息" />
      <el-table v-else :data="latestLostFound" stripe size="small">
        <el-table-column prop="title" label="物品" min-width="100" />
        <el-table-column prop="item_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="lostFoundTypeTag(row.item_type)" size="small">{{ lostFoundTypeLabel(row.item_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="地点" min-width="120" show-overflow-tooltip />
        <el-table-column prop="event_time" label="时间" width="160">
          <template #default="{ row }">{{ formatTime(row.event_time) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getStudentDashboardApi } from '@/api/dashboard'
import { repairStatusLabel, repairStatusType } from '@/api/repairs'
import { lostFoundTypeLabel, lostFoundTypeTag } from '@/api/lostFound'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const myDorm = ref(null)
const recentSwaps = ref([])
const recentRepairs = ref([])
const latestLostFound = ref([])

function swapStatusLabel(s) {
  return { pending: '待审核', approved: '已通过', rejected: '已驳回', completed: '已完成' }[s] || s
}
function swapStatusType(s) {
  return { pending: 'warning', approved: 'success', rejected: 'danger', completed: 'success' }[s] || 'info'
}
function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function loadData() {
  loading.value = true
  try {
    const res = await getStudentDashboardApi()
    myDorm.value = res.data.my_dorm
    recentSwaps.value = res.data.recent_swaps
    recentRepairs.value = res.data.recent_repairs
    latestLostFound.value = res.data.latest_lost_found
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.welcome {
  margin: 0 0 20px;
  font-size: 16px;
  color: #303133;
}
.student-no {
  margin-left: 12px;
  font-size: 14px;
  color: #909399;
}
.panel-card {
  margin-bottom: 16px;
  min-height: 180px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.dorm-main {
  margin: 0 0 8px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}
.dorm-sub {
  margin: 0;
  color: #606266;
}
.mini-list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.mini-list li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}
.mini-list li:last-child {
  border-bottom: none;
}
.mini-text {
  flex: 1;
  font-size: 13px;
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
