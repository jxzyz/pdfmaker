<template>
  <div class="history">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>PDF 生成历史</span>
        </div>
      </template>
      
      <el-table :data="records" v-loading="loading" style="width: 100%">
        <el-table-column prop="file_name" label="文件名" />
        <el-table-column prop="content_data" label="内容" width="200">
          <template #default="{ row }">
            <div v-if="row.content_data">
              <div>姓名：{{ row.content_data.name }}</div>
              <div>生日：{{ row.content_data.birth_date }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="file_size" label="文件大小" width="100">
          <template #default="{ row }">
            {{ formatFileSize(row.file_size) }}
          </template>
        </el-table-column>
        <el-table-column prop="generated_at" label="生成时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleDownload(row)">
              下载
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination" style="margin-top: 20px">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const loading = ref(false)
const records = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 获取历史记录
const fetchHistory = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/pdf/history/', {
      params: {
        page: currentPage.value,
        page_size: pageSize.value
      }
    })
    
    records.value = response.data.results
    total.value = response.data.count
  } catch (error) {
    console.error('获取历史失败:', error)
    ElMessage.error('获取历史记录失败')
  } finally {
    loading.value = false
  }
}

// 下载 PDF
const handleDownload = (row) => {
  const link = document.createElement('a')
  link.href = row.download_url
  link.download = row.file_name
  link.click()
  ElMessage.success('开始下载')
}

// 分页事件
const handlePageChange = (page) => {
  currentPage.value = page
  fetchHistory()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  fetchHistory()
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}

onMounted(() => {
  fetchHistory()
})
</script>

<style scoped>
.history {
  max-width: 1200px;
  margin: 0 auto;
}

.pagination {
  display: flex;
  justify-content: center;
}
</style>
