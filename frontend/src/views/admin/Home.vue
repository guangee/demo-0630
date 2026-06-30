<template>
  <div v-loading="loading" class="dashboard">
    <p class="welcome">欢迎，{{ userStore.user?.full_name || userStore.user?.username }}！</p>

    <el-row :gutter="16" class="stat-row">
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.student_total }}</div>
          <div class="stat-label">学生总数</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.occupancy_rate }}%</div>
          <div class="stat-label">入住率</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card stat-warning">
          <div class="stat-value">{{ stats.pending_swaps }}</div>
          <div class="stat-label">待审调换</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card stat-danger">
          <div class="stat-value">{{ stats.pending_repairs }}</div>
          <div class="stat-label">待处理报修</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.active_lost_found }}</div>
          <div class="stat-label">进行中失物</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="8" :md="6" :lg="4">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.assigned_total }}/{{ stats.total_beds }}</div>
          <div class="stat-label">已入住/总床位</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="panel-row">
      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>待审批调换申请</span>
              <el-button link type="primary" @click="router.push('/admin/swap-review')">查看全部</el-button>
            </div>
          </template>
          <el-empty v-if="!pendingSwaps.length" description="暂无待审批申请" />
          <el-table v-else :data="pendingSwaps" stripe size="small">
            <el-table-column prop="student_name" label="姓名" width="90" />
            <el-table-column prop="reason" label="原因" min-width="120" show-overflow-tooltip />
            <el-table-column prop="created_at" label="申请时间" width="150">
              <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>待处理报修工单</span>
              <el-button link type="primary" @click="router.push('/admin/repairs')">查看全部</el-button>
            </div>
          </template>
          <el-empty v-if="!pendingRepairs.length" description="暂无待处理报修" />
          <el-table v-else :data="pendingRepairs" stripe size="small">
            <el-table-column prop="student_name" label="姓名" width="90" />
            <el-table-column prop="description" label="描述" min-width="120" show-overflow-tooltip />
            <el-table-column prop="created_at" label="提交时间" width="150">
              <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getAdminDashboardApi } from '@/api/dashboard'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const pendingSwaps = ref([])
const pendingRepairs = ref([])
const stats = reactive({
  student_total: 0,
  assigned_total: 0,
  total_beds: 0,
  occupancy_rate: 0,
  pending_swaps: 0,
  pending_repairs: 0,
  active_lost_found: 0,
})

function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function loadData() {
  loading.value = true
  try {
    const res = await getAdminDashboardApi()
    Object.assign(stats, res.data.stats)
    pendingSwaps.value = res.data.pending_swaps
    pendingRepairs.value = res.data.pending_repairs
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
.stat-row .el-col {
  margin-bottom: 16px;
}
.stat-card {
  text-align: center;
}
.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #409eff;
  line-height: 1.2;
}
.stat-warning .stat-value { color: #e6a23c; }
.stat-danger .stat-value { color: #f56c6c; }
.stat-label {
  margin-top: 8px;
  font-size: 13px;
  color: #909399;
}
.panel-row .el-col {
  margin-bottom: 16px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
