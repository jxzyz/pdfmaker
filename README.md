# PDFMaker - PDF 生成服务网站原型

## 项目简介

这是一个基于 Django + Vue 的 PDF 生成服务网站原型，提供用户注册登录、PDF 生成、钱包支付等功能。

## 技术栈

### 后端
- Django 4.2.7
- Django REST Framework
- PostgreSQL
- ReportLab (PDF 生成)
- JWT 认证

### 前端
- Vue 3
- Vite
- Element Plus
- Pinia
- Vue Router

## 功能特性

### 1. 用户系统
- ✅ 邮箱验证码注册
- ✅ JWT Token 登录认证
- ✅ 用户信息管理

### 2. 钱包系统
- ✅ 独立钱包账户
- ✅ 余额查询
- ✅ 资金流水记录
- ✅ 订单记录

### 3. PDF 生成
- ✅ 在线输入信息生成 PDF
- ✅ 自动扣费（2 元/次）
- ✅ PDF 历史记录
- ✅ PDF 下载

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+

### 1. 数据库配置

创建 PostgreSQL 数据库：

```sql
CREATE DATABASE pdfmaker_db;
```

### 2. 后端配置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Mac/Linux
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件
cp .env.example .env

# 编辑 .env 文件，配置数据库和邮箱
# DATABASE_URL=postgresql://postgres:password@localhost:5432/pdfmaker_db
# EMAIL_HOST_USER=your-email@qq.com
# EMAIL_HOST_PASSWORD=your-email-password

# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员
python manage.py createsuperuser

# 启动后端服务
python manage.py runserver
```

后端服务运行在：http://localhost:8000

### 3. 前端配置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动前端开发服务器
npm run dev
```

前端服务运行在：http://localhost:5173

## API 接口文档

### 用户相关

#### 发送验证码
```
POST /api/users/send-code/
Body: { "email": "user@example.com" }
```

#### 用户注册
```
POST /api/users/register/
Body: {
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "verification_code": "123456"
}
```

#### 用户登录
```
POST /api/token/
Body: { "username": "username", "password": "password" }
Response: { "access": "token", "refresh": "token" }
```

#### 获取用户信息
```
GET /api/users/me/
Headers: Authorization: Bearer <token>
```

### PDF 相关

#### 生成 PDF
```
POST /api/pdf/generate/
Headers: Authorization: Bearer <token>
Body: { "name": "张三", "birth_date": "1990-01-01" }
```

#### 获取 PDF 历史
```
GET /api/pdf/history/?page=1&page_size=10
Headers: Authorization: Bearer <token>
```

#### 下载 PDF
```
GET /api/pdf/download/<pdf_id>/
Headers: Authorization: Bearer <token>
```

### 钱包相关

#### 查询余额
```
GET /api/wallet/
Headers: Authorization: Bearer <token>
```

#### 获取资金流水
```
GET /api/wallet/transaction-logs/?page=1&page_size=20
Headers: Authorization: Bearer <token>
```

#### 获取订单历史
```
GET /api/wallet/orders/?page=1&page_size=20
Headers: Authorization: Bearer <token>
```

## 测试账号

原型阶段可以通过 Django Admin 创建测试用户：

1. 访问 http://localhost:8000/admin
2. 使用超级管理员账号登录
3. 在 Users 中创建测试用户
4. 手动为用户钱包充值（通过数据库或 Admin）

## 项目结构

```
pdfmaker/
├── backend/                 # Django 后端
│   ├── users/              # 用户应用
│   ├── pdf_generator/      # PDF 生成应用
│   ├── transactions/       # 交易应用
│   ├── pdfmaker/           # Django 项目配置
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/               # Vue 前端
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   ├── components/    # 通用组件
│   │   ├── stores/        # Pinia 状态管理
│   │   ├── router/        # 路由配置
│   │   └── utils/         # 工具函数
│   └── package.json
│
└── test/                   # 测试目录
```

## 注意事项

1. **邮箱配置**：需要使用真实的 SMTP 邮箱账号，否则无法发送验证码
2. **数据库**：确保 PostgreSQL 服务已启动
3. **跨域**：已配置 CORS，允许前端 5173 端口访问
4. **媒体文件**：生成的 PDF 保存在 `backend/media/` 目录

## 下一步开发建议

### 原型阶段完善
1. 完善前端页面（钱包、历史记录等）
2. 测试邮箱验证码功能
3. 测试 PDF 生成功能

### 生产环境准备
1. 接入真实的微信支付/支付宝
2. 部署到云服务器
3. 配置 HTTPS
4. 使用云存储（OSS/七牛云）存储 PDF 文件
5. 完善错误处理和日志记录
6. 添加单元测试

## 常见问题

### 1. 数据库连接失败
确保 PostgreSQL 服务已启动，并检查 `.env` 文件中的数据库配置。

### 2. 邮件发送失败
检查邮箱 SMTP 配置，确保使用了正确的邮箱账号和授权码。

### 3. 前端无法访问后端
确保后端服务已启动，并检查 `vite.config.js` 中的代理配置。

## 开发者

原型搭建完成时间：2026 年 3 月 10 日
