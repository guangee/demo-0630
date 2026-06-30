import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/Login.vue'),
    meta: { guest: true },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/login/Register.vue'),
    meta: { guest: true },
  },
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      {
        path: '',
        name: 'AdminHome',
        component: () => import('@/views/admin/Home.vue'),
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/Users.vue'),
      },
      {
        path: 'classes',
        name: 'AdminClasses',
        component: () => import('@/views/admin/Classes.vue'),
      },
      {
        path: 'students',
        name: 'AdminStudents',
        component: () => import('@/views/admin/Students.vue'),
      },
      {
        path: 'buildings',
        name: 'AdminBuildings',
        component: () => import('@/views/admin/Buildings.vue'),
      },
      {
        path: 'rooms',
        name: 'AdminRooms',
        component: () => import('@/views/admin/Rooms.vue'),
      },
      {
        path: 'assignments',
        name: 'AdminAssignments',
        component: () => import('@/views/admin/Assignments.vue'),
      },
      {
        path: 'floor-view',
        name: 'AdminFloorView',
        component: () => import('@/views/admin/FloorView.vue'),
      },
      {
        path: 'swap-review',
        name: 'AdminSwapReview',
        component: () => import('@/views/admin/SwapReview.vue'),
      },
      {
        path: 'repairs',
        name: 'AdminRepairs',
        component: () => import('@/views/admin/RepairManage.vue'),
      },
      {
        path: 'lost-found',
        name: 'AdminLostFound',
        component: () => import('@/views/admin/LostFoundManage.vue'),
      },
      {
        path: 'reports',
        name: 'AdminReports',
        component: () => import('@/views/admin/Reports.vue'),
      },
    ],
  },
  {
    path: '/student',
    component: () => import('@/layouts/StudentLayout.vue'),
    meta: { requiresAuth: true, role: 'student' },
    children: [
      {
        path: '',
        name: 'StudentHome',
        component: () => import('@/views/student/Home.vue'),
      },
      {
        path: 'profile',
        name: 'StudentProfile',
        component: () => import('@/views/student/Profile.vue'),
      },
      {
        path: 'dorm',
        name: 'StudentDorm',
        component: () => import('@/views/student/Dorm.vue'),
      },
      {
        path: 'swap',
        name: 'StudentSwap',
        component: () => import('@/views/student/SwapApply.vue'),
      },
      {
        path: 'repair',
        name: 'StudentRepair',
        component: () => import('@/views/student/RepairApply.vue'),
      },
      {
        path: 'lost-found',
        name: 'StudentLostFound',
        component: () => import('@/views/student/LostFoundBrowse.vue'),
      },
    ],
  },
  {
    path: '/forbidden',
    name: 'Forbidden',
    component: () => import('@/views/error/Forbidden.vue'),
  },
  {
    path: '/',
    redirect: '/login',
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/NotFound.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const userStore = useUserStore()

  if (to.meta.guest && userStore.isLoggedIn) {
    return next(userStore.isAdmin ? '/admin' : '/student')
  }

  if (to.meta.requiresAuth) {
    if (!userStore.isLoggedIn) {
      return next({ name: 'Login', query: { redirect: to.fullPath } })
    }
    if (to.meta.role && userStore.user?.role !== to.meta.role) {
      return next({ name: 'Forbidden' })
    }
  }

  next()
})

export default router
