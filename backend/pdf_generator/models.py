from django.db import models
from django.conf import settings
import uuid


class PDFGenerationRecord(models.Model):
    """
    PDF 生成记录
    记录每次 PDF 生成的详细信息
    """
    STATUS_CHOICES = (
        ('pending', '生成中'),
        ('success', '生成成功'),
        ('failed', '生成失败'),
    )
    
    id = models.UUIDField('ID', primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='pdf_records',
        verbose_name='用户'
    )
    
    # 文件信息
    file_name = models.CharField('文件名', max_length=255)
    file_path = models.FileField('PDF 文件', upload_to='pdfs/%Y/%m/%d/')
    file_size = models.PositiveIntegerField('文件大小 (字节)', default=0)
    
    # 生成内容数据（JSON 格式，灵活存储各种字段）
    content_data = models.JSONField('生成内容数据', default=dict)
    
    # 状态
    status = models.CharField(
        '状态', 
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending'
    )
    error_message = models.TextField('错误信息', blank=True, null=True)
    
    # 时间
    generated_at = models.DateTimeField('生成时间', auto_now_add=True)
    
    class Meta:
        db_table = 'pdf_generation_records'
        verbose_name = 'PDF 生成记录'
        verbose_name_plural = 'PDF 生成记录'
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.file_name} - {self.user.username}"
