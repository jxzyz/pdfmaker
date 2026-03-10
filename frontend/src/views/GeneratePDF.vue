<template>
  <div class="generate-pdf">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>生成 PDF 文件</span>
        </div>
      </template>
      
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" clearable />
        </el-form-item>
        
        <el-form-item label="出生日期" prop="birth_date">
          <el-date-picker
            v-model="form.birth_date"
            type="date"
            placeholder="选择出生日期"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item>
          <el-alert
            title="生成 PDF 将扣除 2.00 元费用"
            type="info"
            :closable="false"
            show-icon
            style="margin-bottom: 20px"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSubmit">
            生成 PDF
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  name: '',
  birth_date: ''
})

const rules = {
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  birth_date: [
    { required: true, message: '请选择出生日期', trigger: 'change' }
  ]
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      
      try {
        const response = await axios.post('/api/pdf/generate/', {
          name: form.name,
          birth_date: form.birth_date
        })
        
        ElMessage.success('PDF 生成成功')
        
        // 提供下载
        const link = document.createElement('a')
        link.href = response.data.download_url
        link.download = response.data.file_name
        link.click()
        
        handleReset()
      } catch (error) {
        console.error('生成失败:', error)
        const errorMsg = error.response?.data?.error || '生成失败，请重试'
        ElMessage.error(errorMsg)
      } finally {
        loading.value = false
      }
    }
  })
}

const handleReset = () => {
  if (!formRef.value) return
  formRef.value.resetFields()
}
</script>

<style scoped>
.generate-pdf {
  max-width: 600px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
