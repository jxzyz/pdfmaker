from django.contrib.auth.models import AbstractUser
from django.db import models
from decimal import Decimal
from django.conf import settings


class User(AbstractUser):
    """
    扩展 Django 自带用户模型
    """
    phone = models.CharField('手机号', max_length=11, blank=True, null=True, unique=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    is_verified = models.BooleanField('已认证', default=False)
    
    # 统计信息
    total_generated = models.PositiveIntegerField('生成总数', default=0)
    total_spent = models.DecimalField('总消费金额', max_digits=10, decimal_places=2, default=0.00)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
    
    def __str__(self):
        return self.username
    
    def get_wallet(self):
        """获取用户钱包（自动创建如果不存在）"""
        wallet, created = Wallet.objects.get_or_create(user=self)
        return wallet
    
    def get_balance(self):
        """获取账户余额"""
        return self.get_wallet().balance


class Wallet(models.Model):
    """
    用户钱包账户
    每个用户有且仅有一个钱包
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wallet',
        verbose_name='用户'
    )
    
    # 账户余额
    balance = models.DecimalField(
        '账户余额',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    # 冻结金额（可选）
    frozen_balance = models.DecimalField(
        '冻结金额',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    # 累计充值金额
    total_recharged = models.DecimalField(
        '累计充值',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    # 累计消费金额
    total_consumed = models.DecimalField(
        '累计消费',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'wallets'
        verbose_name = '钱包'
        verbose_name_plural = '钱包'
    
    def __str__(self):
        return f"{self.user.username}的钱包 - ¥{self.balance}"
    
    def deposit(self, amount, description='充值'):
        """
        存入金额
        :param amount: 金额（Decimal）
        :param description: 描述
        """
        from decimal import Decimal
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("充值金额必须大于 0")
        
        self.balance += amount
        self.total_recharged += amount
        self.save()
        
        # 记录流水
        from transactions.models import TransactionLog
        TransactionLog.objects.create(
            wallet=self,
            type='deposit',
            amount=amount,
            balance_after=self.balance,
            description=description
        )
    
    def withdraw(self, amount, description='消费'):
        """
        支出金额
        :param amount: 金额（Decimal）
        :param description: 描述
        """
        from decimal import Decimal
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("支出金额必须大于 0")
        if amount > self.balance:
            raise ValueError("余额不足")
        
        self.balance -= amount
        self.total_consumed += amount
        self.save()
        
        # 记录流水
        from transactions.models import TransactionLog
        TransactionLog.objects.create(
            wallet=self,
            type='withdraw',
            amount=amount,
            balance_after=self.balance,
            description=description
        )
