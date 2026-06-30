<template>
  <div class="page">
    <el-card>
      <template #header>
        <span>楼层入住视图</span>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="楼栋">
          <el-select v-model="buildingId" placeholder="选择楼栋" style="width: 160px" @change="loadFloor">
            <el-option v-for="b in buildings" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="楼层">
          <el-input-number v-model="floor" :min="1" :max="99" @change="loadFloor" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadFloor">查看</el-button>
        </el-form-item>
      </el-form>

      <div v-if="viewData" v-loading="loading">
        <h3>{{ viewData.building_name }} — {{ viewData.floor }} 层</h3>
        <el-empty v-if="!viewData.rooms.length" description="该楼层暂无房间" />
        <el-row v-else :gutter="16">
          <el-col v-for="room in viewData.rooms" :key="room.id" :span="8" style="margin-bottom: 16px">
            <el-card shadow="hover" class="room-card">
              <template #header>
                <div class="room-header">
                  <span>{{ room.room_no }} 室</span>
                  <el-tag size="small" :type="room.gender_limit === 'male' ? '' : 'danger'">
                    {{ room.gender_limit === 'male' ? '男生' : '女生' }}
                  </el-tag>
                </div>
              </template>
              <p class="room-meta">床位 {{ room.occupied_count }} / {{ room.bed_count }}</p>
              <ul v-if="room.occupants.length" class="occupant-list">
                <li v-for="o in room.occupants" :key="o.bed_no">
                  {{ o.bed_no }} 号床：{{ o.student_name }}（{{ o.student_no }}）
                </li>
              </ul>
              <p v-else class="empty-bed">暂无入住</p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getAllBuildingsApi } from '@/api/buildings'
import { getFloorViewApi } from '@/api/dorms'

const loading = ref(false)
const buildings = ref([])
const buildingId = ref(null)
const floor = ref(1)
const viewData = ref(null)

async function loadBuildings() {
  const res = await getAllBuildingsApi()
  buildings.value = res.data.items
  if (buildings.value.length) {
    buildingId.value = buildings.value[0].id
    await loadFloor()
  }
}

async function loadFloor() {
  if (!buildingId.value) return
  loading.value = true
  try {
    const res = await getFloorViewApi(buildingId.value, floor.value)
    viewData.value = res.data
  } finally {
    loading.value = false
  }
}

onMounted(loadBuildings)
</script>

<style scoped>
.search-form { margin-bottom: 20px; }
.room-header { display: flex; justify-content: space-between; align-items: center; }
.room-meta { color: #909399; font-size: 13px; margin: 0 0 8px; }
.occupant-list { margin: 0; padding-left: 18px; font-size: 14px; }
.empty-bed { color: #c0c4cc; font-size: 13px; margin: 0; }
h3 { margin: 0 0 16px; }
</style>
