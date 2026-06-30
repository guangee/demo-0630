<template>
  <el-container class="layout">
    <el-aside :width="asideWidth" class="aside">
      <div class="logo">宿舍管理系统</div>
      <el-menu :default-active="$route.path" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409eff">
        <el-menu-item index="/admin">首页</el-menu-item>
        <el-menu-item index="/admin/classes">班级管理</el-menu-item>
        <el-menu-item index="/admin/students">学生管理</el-menu-item>
        <el-menu-item index="/admin/buildings">宿舍楼</el-menu-item>
        <el-menu-item index="/admin/rooms">房间管理</el-menu-item>
        <el-menu-item index="/admin/assignments">宿舍分配</el-menu-item>
        <el-menu-item index="/admin/floor-view">楼层视图</el-menu-item>
        <el-menu-item index="/admin/swap-review">调换审批</el-menu-item>
        <el-menu-item index="/admin/repairs">报修管理</el-menu-item>
        <el-menu-item index="/admin/lost-found">失物招领</el-menu-item>
        <el-menu-item index="/admin/reports">数据统计</el-menu-item>
        <el-menu-item index="/admin/users">账号管理</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container class="main-wrap">
      <el-header class="header">
        <div class="header-left">
          <el-button class="menu-toggle" link @click="collapsed = !collapsed">
            <el-icon><Menu /></el-icon>
          </el-button>
          <span>管理员端</span>
        </div>
        <div class="user-info">
          <span>{{ userStore.user?.full_name || userStore.user?.username }}</span>
          <el-button type="danger" link @click="handleLogout">退出</el-button>
        </div>
      </el-header>
      <el-main>
        <AppBreadcrumb role="admin" />
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Menu } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import AppBreadcrumb from '@/components/AppBreadcrumb.vue'

const router = useRouter()
const userStore = useUserStore()
const collapsed = ref(false)
const asideWidth = computed(() => (collapsed.value ? '64px' : '220px'))

function handleLogout() {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
}

.aside {
  background: #304156;
  transition: width 0.2s;
  overflow: hidden;
}

.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-weight: bold;
  font-size: 16px;
  white-space: nowrap;
  overflow: hidden;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #ebeef5;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.menu-toggle {
  display: none;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.main-wrap {
  min-width: 0;
}

@media (max-width: 768px) {
  .menu-toggle {
    display: inline-flex;
  }

  .logo {
    font-size: 14px;
  }
}
</style>
