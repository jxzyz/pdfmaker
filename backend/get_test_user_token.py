#!/usr/bin/env python3
"""
获取测试用户的 JWT Token
使用方法：python get_test_user_token.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pdfmaker.settings')
django.setup()

from users.models import User
from rest_framework_simplejwt.tokens import RefreshToken

def get_user_token():
    try:
        # 获取用户
        user = User.objects.get(username='jxzyz')
        
        # 生成 token
       refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
       refresh_token = str(refresh)
        
        print('=' * 60)
        print('✅ 登录成功！')
        print('=' * 60)
        print(f'用户名：{user.username}')
        print(f'邮  箱：{user.email}')
        print(f'余  额：¥{user.get_balance()}')
        print()
        print('Access Token:')
        print(access_token)
        print()
        print('Refresh Token:')
        print(refresh_token)
        print()
        print('=' * 60)
        print('前端登录使用方法：')
        print('1. 访问 http://localhost:5173')
        print('2. 使用用户名 jxzyz 和密码 zhangyouzhe 登录')
        print('3. 系统会自动保存 token 并跳转到首页')
        print('=' * 60)
        
    except User.DoesNotExist:
        print('❌ 用户不存在，请先运行 quick_create_user.py 创建用户')

if __name__ == '__main__':
    get_user_token()
