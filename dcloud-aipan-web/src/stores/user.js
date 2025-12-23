import { defineStore } from 'pinia'
import { getUserDetail } from '../api/account'

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    token: localStorage.getItem('token') || ''
  }),
  
  actions: {
    setToken(token) {
      this.token = token
      localStorage.setItem('token', token)
    },
    
    clearToken() {
      this.token = ''
      this.userInfo = null
      localStorage.removeItem('token')
    },
    
    async fetchUserInfo() {
      try {
        const data = await getUserDetail()
        this.userInfo = data
        return data
      } catch (error) {
        console.error('获取用户信息失败', error)
      }
    }
  }
})