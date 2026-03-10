<template>
  <div class="register-container">
    <el-card class="register-card">
      <template #header>
        <div class="card-header">
          <h2>注册账号</h2>
          <p>创建您的 PDFMaker 账号</p>
        </div>
      </template>
      
      <el-form :model="registerForm" :rules="rules" ref="formRef" size="large">
        <el-form-item prop="email">
          <el-input
            v-model="registerForm.email"
            type="email"
            placeholder="邮箱地址"
            prefix-icon="Message"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="verificationCode">
          <div style="display: flex; gap: 10px;">
            <el-input
              v-model="registerForm.verificationCode"
              placeholder="验证码"
              prefix-icon="Key"
              clearable
              style="flex: 1"
            />
            <el-button
              :disabled="countdown > 0"
              @click="handleSendCode"
              :loading="sendingCode"
            >
              {{ countdown > 0 ? `${countdown}秒后重试` : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>
        
        <el-form-item prop="username">
          <el-input
            v-model="registerForm.username"
            placeholder="用户名（可选，默认为邮箱前缀）"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="密码（至少 6 位）"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleRegister"
            style="width: 100%"
          >
            注册
          </el-button>
        </el-form-item>
        
        <div class="footer-links">
          <el-link type="primary" @click="$router.push('/login')">
            已有账号？立即登录
          </el-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const sendingCode = ref(false)
const countdown = ref(0)

const registerForm = reactive({
  email: '',
  username: '',
  password: '',
  verificationCode: ''
})

const rules = {
  email: [
    { required: true, type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  verificationCode: [
    { required: true, message: '请输入验证码', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少 6 位', trigger: 'blur' }
  ]
}

// 倒计时
let timer = null
const startCountdown = () => {
  countdown.value = 60
  timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      clearInterval(timer)
    }
  }, 1000)
}

// 发送验证码
const handleSendCode = async () => {
  if (!registerForm.email) {
    ElMessage.warning('请先输入邮箱地址')
    return
  }
  
  sendingCode.value = true
  const result = await userStore.sendVerificationCode(registerForm.email)
  sendingCode.value = false
  
  if (result.success) {
    ElMessage.success(result.message || '验证码已发送')
    startCountdown()
  } else {
    ElMessage.error(result.error)
  }
}

// 注册
const handleRegister = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      
      const result = await userStore.register(
        registerForm.email,
        registerForm.username || registerForm.email.split('@')[0],
        registerForm.password,
        registerForm.verificationCode
      )
      
      loading.value = false
      
      if (result.success) {
        ElMessage.success('注册成功')
        router.push('/')
      } else {
        ElMessage.error(typeof result.error === 'string' ? result.error : '注册失败')
      }
    }
  })
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  width: 450px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0 0 10px 0;
  color: #667eea;
  font-size: 28px;
}

.card-header p {
  margin: 0;
  color: #999;
  font-size: 14px;
}

.footer-links {
  text-align: center;
  margin-top: 10px;
}
</style>
