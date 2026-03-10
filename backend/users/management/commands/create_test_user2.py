"""
创建测试用户的 Django 管理命令
使用方法：python manage.py create_test_user2
"""

from django.core.management.base import BaseCommand, CommandError
from users.models import User, Wallet
from decimal import Decimal


class Command(BaseCommand):
    help = '创建测试用户并设置余额'

    def handle(self, *args, **options):
        username = 'jxzyz'
        password = 'zhangyouzhe'
        email = '496174744@qq.com'
        balance = 10000
        
        try:
            # 检查用户是否已存在
            if User.objects.filter(username=username).exists():
                self.stdout.write(self.style.WARNING(f'用户 {username} 已存在'))
                # 如果用户已存在，更新余额
                user = User.objects.get(username=username)
                wallet = Wallet.objects.get(user=user)
                wallet.balance = Decimal(str(balance))
                wallet.save()
                self.stdout.write(self.style.SUCCESS(f'✅ 用户 {username} 余额已更新为：¥{balance}'))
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
            
            self.stdout.write(self.style.SUCCESS('✅ 用户创建成功！'))
            self.stdout.write(self.style.SUCCESS(f'   用户名：{username}'))
            self.stdout.write(self.style.SUCCESS(f'   邮箱：{email}'))
            self.stdout.write(self.style.SUCCESS(f'   余额：¥{balance}'))
            self.stdout.write(self.style.SUCCESS(''))
            self.stdout.write(self.style.SUCCESS('现在可以登录使用：http://localhost:5173'))
            
        except Exception as e:
            raise CommandError(f'创建失败：{e}')
