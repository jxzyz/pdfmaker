# PDFMaker 快速开始指南

##  5 分钟快速体验

### 前提条件
确保已安装：
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+

### 第一步：准备数据库

```bash
# 登录 PostgreSQL
psql -U postgres

# 创建数据库
CREATE DATABASE pdfmaker_db;

# 退出
\q
```

### 第二步：配置环境变量

```bash
# 进入后端目录
cd backend

# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件
vim .env  # 或使用其他编辑器
```

**必须配置的内容：**

```ini
# 数据库配置（根据你的实际情况修改）
POSTGRES_DB=pdfmaker_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=你的数据库密码
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# 邮箱配置（用于发送验证码）
EMAIL_HOST_USER=your-email@qq.com
EMAIL_HOST_PASSWORD=your-email-授权码  # QQ 邮箱需要授权码，不是登录密码
DEFAULT_FROM_EMAIL=your-email@qq.com

# 如果使用 QQ 邮箱，其他配置通常是：
EMAIL_HOST=smtp.qq.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
```

### 第三步：初始化后端

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Mac/Linux
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级管理员（用于访问 Admin 后台）
python manage.py createsuperuser
# 按提示输入用户名、邮箱、密码
```

### 第四步：启动后端

```bash
# 确保在 backend 目录，且已激活虚拟环境
python manage.py runserver
```

后端运行在：http://localhost:8000

### 第五步：初始化前端

打开新的终端窗口：

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

### 第六步：启动前端

```bash
# 确保在 frontend 目录
npm run dev
```

前端运行在：http://localhost:5173

---

## ✅ 验证安装

### 1. 访问前端
打开浏览器访问：http://localhost:5173

### 2. 注册账号
1. 点击"立即注册"
2. 输入邮箱、验证码、用户名、密码
3. 点击注册

### 3. 手动充值（原型阶段）

由于原型阶段未接入真实支付，需要通过数据库手动充值：

```bash
# 方法 1：通过 Django Admin
1. 访问 http://localhost:8000/admin
2. 使用超级管理员账号登录
3. 进入 Users → 用户
4. 找到你的用户，点击进入详情
5. 找到关联的 Wallet，手动修改余额
```

或者通过数据库：

```sql
-- 连接数据库
psql -U postgres -d pdfmaker_db

-- 查看所有钱包
SELECT u.username, w.balance FROM users u 
JOIN wallets w ON u.id = w.user_id;

-- 为用户充值（将 username 换成你的用户名）
UPDATE wallets 
SET balance = 100.00 
WHERE user_id = (SELECT id FROM users WHERE username = '你的用户名');
```

### 4. 生成 PDF
1. 登录后访问"生成 PDF"页面
2. 输入姓名、出生日期
3. 点击"生成 PDF"
4. 系统自动扣费 2 元并下载 PDF

### 5. 查看历史
访问"历史记录"页面，查看已生成的 PDF 列表

---

## 🔧 常见问题

### 1. 数据库连接失败

**错误信息：** `could not connect to server`

**解决方案：**
```bash
# 检查 PostgreSQL 是否运行
psql -U postgres

# 如果未运行，启动它
# Mac:
brew services start postgresql

# Linux:
sudo systemctl start postgresql

# Windows:
# 在服务管理器中启动 PostgreSQL 服务
```

### 2. 邮件发送失败

**错误信息：** `Connection refused` 或 `Authentication failed`

**解决方案：**

1. 使用 QQ 邮箱时，需要开启 SMTP 服务并获取授权码：
   - 登录 QQ 邮箱网页版
   - 设置 → 账户
   - 开启"POP3/SMTP 服务"
   - 生成授权码（不是登录密码）

2. 确保 .env 文件中配置正确：
   ```ini
   EMAIL_HOST_USER=你的 QQ 邮箱
   EMAIL_HOST_PASSWORD=授权码（不是登录密码）
   ```

### 3. 前端无法访问后端

**错误信息：** `Network Error`

**解决方案：**
1. 确保后端已启动（http://localhost:8000）
2. 检查 `frontend/vite.config.js` 中的代理配置
3. 确保端口 8000 未被占用

### 4. Python 依赖安装失败

**错误信息：** `Could not find a version that satisfies the requirement`

**解决方案：**
```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 5. npm 依赖安装失败

**解决方案：**
```bash
# 使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install
```

---

## 📝 测试数据

### 创建测试用户并充值

```python
# 进入 Django shell
cd backend
source venv/bin/activate
python manage.py shell

# 执行以下 Python 代码
from users.models import User, Wallet

# 创建测试用户
user = User.objects.create_user(
    username='testuser',
    email='test@example.com',
    password='123456'
)

# 创建钱包并充值
wallet = Wallet.objects.create(user=user)
wallet.balance = 100.00  # 充值 100 元
wallet.save()

print(f"用户 {user.username} 创建成功，余额：¥{wallet.balance}")
```

现在可以使用：
- 用户名：testuser
- 密码：123456
- 余额：100 元

---

## 🎯 下一步

原型已经搭建完成，你可以：

1. **测试核心功能**
   - 用户注册（邮箱验证码）
   - 用户登录
   - 生成 PDF
   - 查看历史
   - 钱包管理

2. **自定义 PDF 模板**
   - 编辑 `backend/pdf_generator/pdf_service.py`
   - 修改 PDF 样式和内容

3. **接入真实支付**
   - 申请微信支付商户号
   - 更新 `backend/transactions/views.py` 的充值接口

4. **部署到生产环境**
   - 购买云服务器
   - 配置 Nginx + Gunicorn
   - 使用云存储（OSS/七牛云）

---

## 📞 技术支持

如遇到问题，请检查：
1. README.md 中的完整文档
2. Django 和 Vue 的官方文档
3. 各依赖库的文档

祝使用愉快！🎉
