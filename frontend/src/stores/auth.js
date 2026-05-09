import { defineStore } from 'pinia'
import { authApi } from '../api/market'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null')
  }),
  getters: {
    isAuthed: (state) => Boolean(state.token),
    role: (state) => state.user?.role || 'guest'
  },
  actions: {
    setSession(payload) {
      this.token = payload.access_token
      this.user = payload.user
      localStorage.setItem('token', this.token)
      localStorage.setItem('user', JSON.stringify(this.user))
    },
    async login(form) {
      const result = await authApi.login(form)
      this.setSession(result)
      return result
    },
    async register(form) {
      return authApi.register(form)
    },
    async fetchMe() {
      const user = await authApi.me()
      this.user = user
      localStorage.setItem('user', JSON.stringify(user))
      return user
    },
    async updateProfile(form) {
      const user = await authApi.updateMe(form)
      this.user = user
      localStorage.setItem('user', JSON.stringify(user))
      return user
    },
    async changePassword(form) {
      return authApi.changePassword(form)
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})
