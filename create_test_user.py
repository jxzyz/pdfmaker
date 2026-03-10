#!/usr/bin/env python
"""
创建测试用户并设置余额
使用方法：python create_test_user.py
"""

import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pdfmaker.settings')
django.setup()

from users.models import User, Wallet
from decimal import Decimal

def create_user_with_balance(username, password, email, balance=10000):
    """
    创建用户并设置余额
    
    :param username: 用户名
    :param password: 密码
    :param email: 邮箱
    :param balance: 初始余额
    """
    try:
        # 检查用户是否已存在
        if User.objects.filter(username=username).exists():
            print(f"❌ 用户 {username} 已存在")
            # 如果用户已存在，更新余额
            user = User.objects.get(username=username)
            wallet = Wallet.objects.get(user=user)
            wallet.balance = Decimal(str(balance))
            wallet.save()
            print(f"✅ 用户 {username} 余额已更新为：¥{balance}")
            return
        
        # 创建用户
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )
        
        # 创建钱包并设置余额
        wallet = Wallet.objects.create(
            user=user,
            balance=Decimal(str(balance))
        )
        
        print(f"✅ 用户创建成功！")
        print(f"   用户名：{username}")
        print(f"   邮箱：{email}")
        print(f"   余额：¥{balance}")
        print(f"")
        print(f"现在可以登录使用：http://localhost:5173")
        
    except Exception as e:
        print(f"❌ 创建失败：{e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # 创建用户 jxzyz
    create_user_with_balance(
        username='jxzyz',
        password='zhangyouzhe',
        email='496174744@qq.com',
        balance=10000
    )
