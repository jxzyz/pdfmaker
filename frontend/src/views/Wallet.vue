<template>
  <div class="wallet">
    <el-row :gutter="20">
      <!-- 钱包卡片 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>我的钱包</span>
            </div>
          </template>
          
          <div class="wallet-info">
            <div class="balance">
              <div class="label">账户余额</div>
              <div class="amount">¥{{ walletInfo.balance }}</div>
            </div>
            
            <div class="stats">
              <div class="stat-item">
                <div class="stat-label">累计充值</div>
                <div class="stat-value">¥{{ walletInfo.total_recharged }}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">累计消费</div>
                <div class="stat-value">¥{{ walletInfo.total_consumed }}</div>
              </div>
            </div>
            
            <el-button type="primary" style="width: 100%; margin-top: 20px" @click="showRecharge = true">
              充值
            </el-button>
          </div>
        </el-card>
      </el-col>
      
      <!-- 用户信息 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>个人信息</span>
            </div>
          </template>
          
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户名">
              {{ userStore.userInfo?.username }}
            </el-descriptions-item>
            <el-descriptions-item label="邮箱">
              {{ userStore.userInfo?.email }}
            </el-descriptions-item>
            <el-descriptions-item label="手机号">
              {{ userStore.userInfo?.phone || '未设置' }}
            </el-descriptions-item>
            <el-descriptions-item label="生成总数">
              {{ userStore.userInfo?.total_generated || 0 }} 次
            </el-descriptions-item>
            <el-descriptions-item label="总消费">
              ¥{{ userStore.userInfo?.total_spent || '0.00' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 资金流水 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>资金流水</span>
        </div>
      </template>
      
      <el-table :data="transactionLogs" v-loading="loadingLogs" style="width: 100%">
        <el-table-column prop="type" label="类型" width="100" />
        <el-table-column prop="amount" label="金额" width="120">
          <template #default="{ row }">
            <span :style="{ color: row.type === '充值' ? '#67C23A' : '#F56C6C' }">
              {{ row.type === '充值' ? '+' : '-' }}¥{{ row.amount }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="balance_after" label="余额" width="120">
          <template #default="{ row }">
            ¥{{ row.balance_after }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
    </el-card>
    
    <!-- 充值对话框 -->
    <el-dialog v-model="showRecharge" title="充值" width="400px">
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额">
          <el-input-number v-model="rechargeForm.amount" :min="1" :max="10000" style="width: 100%" />
        </el-form-item>
        <el-form-item label="支付方式">
          <el-select v-model="rechargeForm.payment_method" style="width: 100%">
            <el-option label="微信支付" value="wechat" />
            <el-option label="支付宝" value="alipay" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRecharge = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">确认充值</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const userStore = useUserStore()
const loadingLogs = ref(false)
const showRecharge = ref(false)

const walletInfo = reactive({
  balance: '0.00',
  total_recharged: '0.00',
  total_consumed: '0.00'
})

const transactionLogs = ref([])

const rechargeForm = reactive({
  amount: 100,
  payment_method: 'wechat'
})

// 获取钱包信息
const fetchWallet = async () => {
  try {
    const response = await axios.get('/api/wallet/')
    walletInfo.balance = response.data.balance
    walletInfo.total_recharged = response.data.total_recharged
    walletInfo.total_consumed = response.data.total_consumed
  } catch (error) {
    console.error('获取钱包信息失败:', error)
  }
}

// 获取资金流水
const fetchTransactionLogs = async () => {
  loadingLogs.value = true
  try {
    const response = await axios.get('/api/wallet/transaction-logs/', {
      params: { page: 1, page_size: 20 }
    })
    transactionLogs.value = response.data.results.map(log => ({
      ...log,
      created_at: log.created_at
    }))
  } catch (error) {
    console.error('获取流水失败:', error)
  } finally {
    loadingLogs.value = false
  }
}

// 充值
const handleRecharge = async () => {
  try {
    const response = await axios.post('/api/wallet/recharge/', {
      amount: rechargeForm.amount,
      payment_method: rechargeForm.payment_method
    })
    
    ElMessage.success(response.data.message || '充值请求已创建')
    showRecharge.value = false
    
    // 刷新钱包信息
    fetchWallet()
  } catch (error) {
    console.error('充值失败:', error)
    ElMessage.error(error.response?.data?.error || '充值失败')
  }
}

onMounted(async () => {
  await userStore.fetchUserInfo()
  fetchWallet()
  fetchTransactionLogs()
})
</script>

<style scoped>
.wallet {
  max-width: 1200px;
  margin: 0 auto;
}

.wallet-info {
  text-align: center;
  padding: 20px 0;
}

.balance {
  margin-bottom: 30px;
}

.balance .label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.balance .amount {
  font-size: 48px;
  color: #F56C6C;
  font-weight: bold;
}

.stats {
  display: flex;
  justify-content: space-around;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 20px;
  color: #606266;
  font-weight: bold;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
