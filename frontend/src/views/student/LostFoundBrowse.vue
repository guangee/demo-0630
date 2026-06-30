<template>
  <div class="page">
    <el-card>
      <template #header>
        <span>失物招领</span>
      </template>

      <el-form :inline="true" class="search-form" @submit.prevent="handleSearch">
        <el-form-item label="类型">
          <el-select v-model="query.item_type" placeholder="全部" clearable style="width: 120px" @change="handleSearch">
            <el-option v-for="o in LOST_FOUND_TYPE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="物品 / 地点 / 描述" clearable @clear="handleSearch" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="loading" :data="list" stripe border @row-click="openDetail">
        <el-table-column prop="title" label="物品" min-width="120" />
        <el-table-column prop="item_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="lostFoundTypeTag(row.item_type)" size="small">{{ lostFoundTypeLabel(row.item_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="地点" min-width="120" show-overflow-tooltip />
        <el-table-column prop="event_time" label="时间" width="170">
          <template #default="{ row }">{{ formatTime(row.event_time) }}</template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="160" show-overflow-tooltip />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="openDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="详细信息" width="480px" destroy-on-close>
      <el-descriptions v-if="current" :column="1" border>
        <el-descriptions-item label="类型">
          <el-tag :type="lostFoundTypeTag(current.item_type)" size="small">{{ lostFoundTypeLabel(current.item_type) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="物品">{{ current.title }}</el-descriptions-item>
        <el-descriptions-item label="描述">{{ current.description }}</el-descriptions-item>
        <el-descriptions-item label="地点">{{ current.location }}</el-descriptions-item>
        <el-descriptions-item label="时间">{{ formatTime(current.event_time) }}</el-descriptions-item>
        <el-descriptions-item label="联系方式">{{ current.contact }}</el-descriptions-item>
        <el-descriptions-item label="发布时间">{{ formatTime(current.created_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import {
  LOST_FOUND_TYPE_OPTIONS,
  getLostFoundListApi,
  lostFoundTypeLabel,
  lostFoundTypeTag,
} from '@/api/lostFound'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const detailVisible = ref(false)
const current = ref(null)
const query = reactive({ page: 1, page_size: 20, keyword: '', item_type: '' })

function formatTime(v) {
  return v ? new Date(v).toLocaleString('zh-CN') : '—'
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getLostFoundListApi({
      page: query.page,
      page_size: query.page_size,
      keyword: query.keyword || undefined,
      item_type: query.item_type || undefined,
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

function openDetail(row) {
  current.value = row
  detailVisible.value = true
}

onMounted(fetchList)
</script>

<style scoped>
.search-form { margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
:deep(.el-table__row) { cursor: pointer; }
</style>
