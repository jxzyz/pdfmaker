from django.db import models
from django.conf import settings
import uuid
from decimal import Decimal


class Transaction(models.Model):
    """
    交易记录表 - 服务订单
    记录用户购买服务的订单信息
    """
    SERVICE_TYPE_CHOICES = (
        ('pdf_generation', 'PDF 生成服务'),
        ('pdf_download', 'PDF 下载服务'),
        ('express_service', '加急服务'),
        ('custom_template', '定制模板服务'),
    )
    
    STATUS_CHOICES = (
        ('pending', '待支付'),
        ('success', '支付成功'),
        ('failed', '支付失败'),
        ('refunded', '已退款'),
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('balance', '余额支付'),
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
    )
    
    id = models.UUIDField('ID', primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='用户'
    )
    
    # 订单信息
    order_no = models.CharField('订单号', max_length=64, unique=True)
    service_type = models.CharField(
        '服务类型',
        max_length=50,
        choices=SERVICE_TYPE_CHOICES,
        default='pdf_generation'
    )
    service_description = models.CharField('服务描述', max_length=255, blank=True, null=True)
    
    # 金额信息
    amount = models.DecimalField('总金额', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('次数', default=1)
    unit_price = models.DecimalField('单价', max_digits=10, decimal_places=2)
    
    # 支付方式
    payment_method = models.CharField(
        '支付方式',
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='balance'
    )
    
    # 第三方支付信息（微信支付/支付宝）
    transaction_id = models.CharField(
        '第三方支付流水号',
        max_length=64,
        blank=True,
        null=True
    )
    
    # 关联的 PDF 记录
    pdf_record = models.ForeignKey(
        'pdf_generator.PDFGenerationRecord',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    
    # 状态
    status = models.CharField(
        '状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # 备注
    remark = models.TextField('备注', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    paid_at = models.DateTimeField('支付成功时间', blank=True, null=True)
    
    class Meta:
        db_table = 'orders'
        verbose_name = '订单'
        verbose_name_plural = '订单'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order_no} - ¥{self.amount}"
    
    def save(self, *args, **kwargs):
        """自动生成订单号"""
        if not self.order_no:
            from datetime import datetime
            self.order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{str(self.id)[:8].upper()}"
        super().save(*args, **kwargs)


class TransactionLog(models.Model):
    """
    资金流水记录表
    记录每一笔资金变动（充值、消费、退款）
    """
    TYPE_CHOICES = (
        ('deposit', '充值'),
        ('withdraw', '消费'),
        ('refund', '退款'),
        ('transfer', '转账'),
    )
    
    id = models.UUIDField('ID', primary_key=True, default=uuid.uuid4, editable=False)
    wallet = models.ForeignKey(
        'users.Wallet',
        on_delete=models.CASCADE,
        related_name='transaction_logs',
        verbose_name='钱包'
    )
    
    # 交易类型
    type = models.CharField(
        '类型',
        max_length=20,
        choices=TYPE_CHOICES
    )
    
    # 金额
    amount = models.DecimalField('金额', max_digits=10, decimal_places=2)
    
    # 交易后余额
    balance_after = models.DecimalField('交易后余额', max_digits=10, decimal_places=2)
    
    # 关联的订单（可选）
    order = models.ForeignKey(
        Transaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='logs'
    )
    
    # 描述
    description = models.CharField('描述', max_length=255)
    
    # 备注
    remark = models.TextField('备注', blank=True, null=True)
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'transaction_logs'
        verbose_name = '资金流水'
        verbose_name_plural = '资金流水'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_type_display()} - ¥{self.amount}"


class Recharge(models.Model):
    """
    充值记录表
    记录用户的充值行为
    """
    STATUS_CHOICES = (
        ('pending', '待支付'),
        ('success', '充值成功'),
        ('failed', '充值失败'),
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
    )
    
    id = models.UUIDField('ID', primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recharges',
        verbose_name='用户'
    )
    
    # 充值单号
    recharge_no = models.CharField('充值单号', max_length=64, unique=True)
    amount = models.DecimalField('充值金额', max_digits=10, decimal_places=2)
    
    # 支付方式
    payment_method = models.CharField(
        '支付方式',
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )
    
    # 第三方支付流水号
    transaction_id = models.CharField(
        '第三方支付流水号',
        max_length=64,
        blank=True,
        null=True
    )
    
    # 状态
    status = models.CharField(
        '状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # 时间
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    paid_at = models.DateTimeField('支付成功时间', blank=True, null=True)
    
    class Meta:
        db_table = 'recharges'
        verbose_name = '充值记录'
        verbose_name_plural = '充值记录'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.recharge_no} - ¥{self.amount}"
    
    def complete_recharge(self):
        """完成充值"""
        if self.status != 'pending':
            raise ValueError("充值单状态不正确")
        
        # 增加用户余额
        wallet = self.user.get_wallet()
        wallet.deposit(self.amount, f"充值{self.recharge_no}")
        
        # 更新充值单状态
        self.status = 'success'
        self.save()
