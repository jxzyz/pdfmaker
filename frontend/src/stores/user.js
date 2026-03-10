import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import request from '@/utils/request'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(localStorage.getItem('access_token') || '')
  const refreshToken = ref(localStorage.getItem('refresh_token') || '')
  const userInfo = ref(null)
  
  // 计算属性
  const isLoggedIn = computed(() => !!token.value)
  const balance = computed(() => userInfo.value?.balance || '0.00')
  
  // 设置 Token
  function setTokens(access, refresh) {
    token.value = access
    refreshToken.value = refresh
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    
    // 设置 axios 默认 header
    axios.defaults.headers.common['Authorization'] = `Bearer ${access}`
  }
  
  // 清除 Token
  function clearTokens() {
    token.value = ''
    refreshToken.value = ''
    userInfo.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    
    delete axios.defaults.headers.common['Authorization']
  }
  
  // 获取用户信息
  async function fetchUserInfo() {
    try {
      const response = await request.get('/api/users/me/')
      userInfo.value = response.data
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      throw error
    }
  }
  
  // 登录
  async function login(username, password) {
    try {
      const response = await request.post('/api/token/', {
        username,
        password
      })
      
      setTokens(response.data.access, response.data.refresh)
      await fetchUserInfo()
      
      return { success: true }
    } catch (error) {
      console.error('登录失败:', error)
      return {
        success: false,
        error: error.response?.data?.detail || '登录失败'
      }
    }
  }
  
  // 注册
  async function register(email, username, password, verificationCode) {
    try {
      const response = await request.post('/api/users/register/', {
        email,
        username,
        password,
        verification_code: verificationCode
      })
      
      setTokens(response.data.access, response.data.refresh)
      userInfo.value = response.data.user
      
      return { success: true }
    } catch (error) {
      console.error('注册失败:', error)
      return {
        success: false,
        error: error.response?.data || '注册失败'
      }
    }
  }
  
  // 发送验证码
  async function sendVerificationCode(email) {
    try {
      const response = await request.post('/api/users/send-code/', { email })
      return { success: true, message: response.data.message }
    } catch (error) {
      console.error('发送验证码失败:', error)
      return {
        success: false,
        error: error.response?.data?.error || '发送验证码失败'
      }
    }
  }
  
  // 登出
  function logout() {
    clearTokens()
  }
  
  // 初始化时设置 token
  if (token.value) {
    axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
  }
  
  return {
    token,
    refreshToken,
    userInfo,
    isLoggedIn,
    balance,
    setTokens,
    clearTokens,
    fetchUserInfo,
    login,
    register,
    sendVerificationCode,
    logout
  }
})
