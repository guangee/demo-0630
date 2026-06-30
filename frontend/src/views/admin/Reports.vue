<template>
  <div v-loading="loading" class="page">
    <el-row :gutter="16">
      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <span>各楼栋入住率</span>
          </template>
          <el-empty v-if="!reports.building_occupancy?.length" description="暂无楼栋数据" />
          <el-table v-else :data="reports.building_occupancy" stripe size="small">
            <el-table-column prop="building_name" label="楼栋" />
            <el-table-column label="入住/床位" width="120">
              <template #default="{ row }">{{ row.assigned }} / {{ row.total_beds }}</template>
            </el-table-column>
            <el-table-column label="入住率" width="160">
              <template #default="{ row }">
                <el-progress :percentage="row.occupancy_rate" :stroke-width="14" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <span>班级学生人数</span>
          </template>
          <el-empty v-if="!reports.students_by_class?.length" description="暂无班级数据" />
          <el-table v-else :data="reports.students_by_class" stripe size="small">
            <el-table-column prop="class_name" label="班级" />
            <el-table-column prop="student_count" label="人数" width="100" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>
            <span>报修工单状态分布</span>
          </template>
          <el-table :data="repairRows" stripe size="small">
            <el-table-column prop="label" label="状态" />
            <el-table-column prop="count" label="数量" width="80" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>
            <span>调换申请状态分布</span>
          </template>
          <el-table :data="swapRows" stripe size="small">
            <el-table-column prop="label" label="状态" />
            <el-table-column prop="count" label="数量" width="80" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { getAdminReportsApi } from '@/api/dashboard'
import { repairStatusLabel } from '@/api/repairs'

const loading = ref(false)
const reports = reactive({
  building_occupancy: [],
  repair_by_status: [],
  swap_by_status: [],
  students_by_class: [],
})

const SWAP_LABELS = {
  pending: '待审核',
  approved: '已通过',
  rejected: '已驳回',
  completed: '已完成',
}

const repairRows = computed(() =>
  (reports.repair_by_status || []).map((r) => ({
    ...r,
    label: repairStatusLabel(r.status),
  }))
)

const swapRows = computed(() =>
  (reports.swap_by_status || []).map((r) => ({
    ...r,
    label: SWAP_LABELS[r.status] || r.status,
  }))
)

async function loadData() {
  loading.value = true
  try {
    const res = await getAdminReportsApi()
    Object.assign(reports, res.data)
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.el-col {
  margin-bottom: 16px;
}
</style>
