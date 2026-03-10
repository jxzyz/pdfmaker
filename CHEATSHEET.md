# PDFMaker 快速参考卡片

## 🚀 快速启动

```bash
# 1. 运行初始化脚本
./setup.sh

# 2. 配置 backend/.env 文件
# 编辑数据库和邮箱配置

# 3. 启动后端（终端 1）
cd backend
source venv/bin/activate
python manage.py runserver

# 4. 启动前端（终端 2）
cd frontend
npm run dev
```

## 🌐 访问地址

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端 | http://localhost:5173 | Vue 前端页面 |
| 后端 API | http://localhost:8000/api/ | REST API |
| Admin | http://localhost:8000/admin/ | Django 管理后台 |

## 📋 核心 API

### 用户认证
```bash
# 发送验证码
POST /api/users/send-code/
{"email": "user@example.com"}

# 注册
POST /api/users/register/
{"email": "", "username": "", "password": "", "verification_code": ""}

# 登录
POST /api/token/
{"username": "", "password": ""}

# 获取用户信息
GET /api/users/me/
Headers: Authorization: Bearer <token>
```

### PDF 生成
```bash
# 生成 PDF
POST /api/pdf/generate/
{"name": "张三", "birth_date": "1990-01-01"}

# 历史记录
GET /api/pdf/history/?page=1&page_size=10

# 下载 PDF
GET /api/pdf/download/<pdf_id>/
```

### 钱包管理
```bash
# 查询余额
GET /api/wallet/

# 资金流水
GET /api/wallet/transaction-logs/

# 订单历史
GET /api/wallet/orders/

# 发起充值
POST /api/wallet/recharge/
{"amount": 100, "payment_method": "wechat"}
```

## 🗄️ 数据库表

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| users | 用户 | username, email, password, total_generated, total_spent |
| wallets | 钱包 | user_id, balance, total_recharged, total_consumed |
| pdf_generation_records | PDF 记录 | user_id, file_name, file_path, content_data, status |
| orders | 订单 | user_id, order_no, service_type, amount, status |
| transaction_logs | 流水 | wallet_id, type, amount, balance_after, description |
| recharges | 充值 | user_id, recharge_no, amount, status |

## 💰 费用设置

| 服务 | 价格 | 说明 |
|------|------|------|
| PDF 生成 | ¥2.00/次 | 基础服务 |
| 加急服务 | ¥5.00/次 | 预留 |
| 定制模板 | ¥10.00/次 | 预留 |

## 🔧 常见问题

### 1. 手动充值
```sql
-- 通过数据库直接充值
UPDATE wallets 
SET balance = 100.00 
WHERE user_id = (SELECT id FROM users WHERE username = '用户名');
```

### 2. 创建测试用户
```python
# Django shell
python manage.py shell

from users.models import User, Wallet
user = User.objects.create_user(username='test', password='123456')
Wallet.objects.create(user=user, balance=100)
```

### 3. 邮箱配置（QQ 邮箱）
```ini
EMAIL_HOST=smtp.qq.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-qq-email
EMAIL_HOST_PASSWORD=授权码（不是密码）
EMAIL_USE_TLS=True
```

## 📦 项目结构

```
pdfmaker/
├── backend/              # Django 后端
│   ├── users/           # 用户 + 钱包
│   ├── pdf_generator/   # PDF 生成
│   └── transactions/    # 交易管理
├── frontend/            # Vue 前端
│   └── src/
│       ├── views/       # 页面
│       ├── stores/      # 状态
│       └── router/      # 路由
└── docs/                # 文档
```

## 🎯 核心功能

✅ 用户注册（邮箱验证码）
✅ 用户登录（JWT）
✅ PDF 生成（ReportLab）
✅ 自动扣费（钱包）
✅ 历史记录
✅ 资金流水
✅ 订单管理

## 📝 重要配置

### backend/.env
```ini
POSTGRES_DB=pdfmaker_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=密码
EMAIL_HOST_USER=邮箱
EMAIL_HOST_PASSWORD=授权码
```

### frontend/vite.config.js
```javascript
proxy: {
  '/api': { target: 'http://localhost:8000' },
  '/media': { target: 'http://localhost:8000' }
}
```

## 🔐 默认账号

通过 `python manage.py createsuperuser` 创建的管理员账号

## 💡 提示

1. 原型阶段需手动充值（Admin 或数据库）
2. 确保 PostgreSQL 服务运行
3. 确保邮箱 SMTP 配置正确
4. PDF 文件保存在 `backend/media/pdfs/`

---

**更多详情查看：**
- README.md - 完整文档
- QUICKSTART.md - 快速开始
- PROJECT_SUMMARY.md - 项目总结
