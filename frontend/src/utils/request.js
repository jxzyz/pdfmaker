import axios from 'axios'

// 创建 axios 实例
const request = axios.create({
  baseURL: '/',  // 使用相对路径，通过 Vite 代理转发
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    console.log('发送请求:', config.url, config)
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response) {
      // 401 Token 过期
      if (error.response.status === 401) {
        console.error('Token 已过期，请重新登录')
        // 可以在这里刷新 token 或跳转到登录页
      }
      console.error('请求失败:', error.response.data)
    } else {
      console.error('网络错误:', error.message)
    }
    return Promise.reject(error)
  }
)

export default request
