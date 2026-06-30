import { defineStore } from 'pinia'
import { loginApi, getMeApi } from '@/api/auth'

const TOKEN_KEY = 'dorm_token'
const USER_KEY = 'dorm_user'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: JSON.parse(localStorage.getItem(USER_KEY) || 'null'),
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    isStudent: (state) => state.user?.role === 'student',
  },

  actions: {
    setAuth(token, user) {
      this.token = token
      this.user = user
      localStorage.setItem(TOKEN_KEY, token)
      localStorage.setItem(USER_KEY, JSON.stringify(user))
    },

    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
    },

    async login(form) {
      const res = await loginApi(form)
      this.setAuth(res.data.access_token, res.data.user)
      return res.data.user
    },

    async fetchMe() {
      const res = await getMeApi()
      this.user = res.data
      localStorage.setItem(USER_KEY, JSON.stringify(res.data))
      return res.data
    },
  },
})
