#!/bin/bash

# PDFMaker 项目快速启动脚本

echo "======================================"
echo "PDFMaker - PDF 生成服务网站"
echo "======================================"
echo ""

# 检查 PostgreSQL
echo "检查 PostgreSQL 服务..."
if ! command -v psql &> /dev/null; then
    echo "❌ 未检测到 PostgreSQL，请先安装 PostgreSQL"
    exit 1
fi

# 检查 Python
echo "检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未检测到 Python3，请先安装 Python 3.8+"
    exit 1
fi

# 检查 Node.js
echo "检查 Node.js..."
if ! command -v node &> /dev/null; then
    echo "❌ 未检测到 Node.js，请先安装 Node.js 16+"
    exit 1
fi

echo "✅ 环境检查通过"
echo ""

# 后端设置
echo "======================================"
echo "设置后端..."
echo "======================================"

cd backend

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装 Python 依赖..."
pip install -r requirements.txt

# 数据库迁移
echo "数据库迁移..."
python manage.py makemigrations
python manage.py migrate

# 创建超级用户提示
echo ""
echo "是否创建超级管理员账号？(y/n)"
read -r create_admin
if [[ $create_admin =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

cd ..

# 前端设置
echo ""
echo "======================================"
echo "设置前端..."
echo "======================================"

cd frontend

# 安装依赖
echo "安装前端依赖..."
npm install

cd ..

# 创建 .env 文件
echo ""
echo "======================================"
echo "创建环境变量文件..."
echo "======================================"

if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "✅ 已创建 backend/.env 文件"
    echo ""
    echo "⚠️  请编辑 backend/.env 文件，配置以下信息："
    echo "   - DATABASE_URL (数据库连接)"
    echo "   - EMAIL_HOST_USER (邮箱账号)"
    echo "   - EMAIL_HOST_PASSWORD (邮箱授权码)"
    echo ""
else
    echo "✅ .env 文件已存在"
fi

echo ""
echo "======================================"
echo "✅ 初始化完成！"
echo "======================================"
echo ""
echo "下一步："
echo "1. 编辑 backend/.env 文件配置数据库和邮箱"
echo "2. 启动后端：cd backend && source venv/bin/activate && python manage.py runserver"
echo "3. 启动前端：cd frontend && npm run dev"
echo ""
echo "访问地址："
echo "- 前端：http://localhost:5173"
echo "- 后端 API: http://localhost:8000/api/"
echo "- Admin: http://localhost:8000/admin/"
echo ""
