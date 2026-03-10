#!/usr/bin/env python3
"""
快速创建测试用户脚本
使用方法：
1. cd backend
2. source venv/bin/activate
3. python quick_create_user.py
"""

import os
import sys

# 确保在正确的目录
if not os.path.exists('manage.py'):
    print("❌ 请在 backend 目录下运行此脚本")
    print("   cd backend")
    sys.exit(1)

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pdfmaker.settings')

import django
django.setup()

from users.models import User, Wallet
from decimal import Decimal

def create_user():
    username = 'jxzyz'
    password = 'zhangyouzhe'
    email = '496174744@qq.com'
    balance = 10000
    
    print("=" * 50)
    print("创建测试用户")
    print("=" * 50)
    
    try:
        # 检查用户是否已存在
        if User.objects.filter(username=username).exists():
            print(f"⚠️  用户 {username} 已存在")
            user = User.objects.get(username=username)
            
            # 更新密码和邮箱
            user.set_password(password)
            user.email = email
            user.save()
            print(f"✅ 用户信息已更新")
            
            # 更新余额
            wallet = Wallet.objects.get(user=user)
            wallet.balance = Decimal(str(balance))
            wallet.total_recharged = Decimal(str(balance))
            wallet.save()
            print(f"✅ 余额已更新为：¥{balance}")
        else:
            # 创建新用户
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email
            )
            print(f"✅ 用户创建成功")
            
            # 创建钱包并设置余额
            wallet = Wallet.objects.create(
                user=user,
                balance=Decimal(str(balance)),
                total_recharged=Decimal(str(balance))
            )
            print(f"✅ 钱包创建成功")
        
        print()
        print("=" * 50)
        print("✅ 完成！")
        print("=" * 50)
        print()
        print(f"用户名：{username}")
        print(f"密  码：{password}")
        print(f"邮  箱：{email}")
        print(f"余  额：¥{balance}")
        print()
        print("现在可以访问 http://localhost:5173 登录使用")
        print()
        
    except Exception as e:
        print(f"❌ 创建失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    create_user()
