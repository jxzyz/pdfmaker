from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils import timezone
from datetime import datetime
from decimal import Decimal
import os
import uuid

from pdf_generator.models import PDFGenerationRecord
from pdf_generator.pdf_service import generate_simple_pdf, generate_pdf_with_table
from transactions.models import Transaction


class GeneratePDFView(APIView):
    """
    生成 PDF 文件
    POST /api/pdf/generate/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        name = request.data.get('name')
        birth_date = request.data.get('birth_date')
        
        # 验证必填字段
        if not name or not birth_date:
            return Response(
                {'error': '姓名和出生日期为必填项'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 检查余额
        wallet = request.user.get_wallet()
        pdf_price = Decimal('2.00')  # PDF 生成价格
        
        if wallet.balance < pdf_price:
            return Response(
                {'error': '余额不足，请先充值', 'balance': str(wallet.balance)},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        try:
            # 创建 PDF 记录
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_name = f"pdf_{name}_{timestamp}.pdf"
            relative_path = f"pdfs/{datetime.now().strftime('%Y/%m/%d')}/{file_name}"
            full_path = os.path.join(settings.MEDIA_ROOT, relative_path)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # 生成 PDF
            generate_simple_pdf(name, birth_date, full_path)
            
            # 获取文件大小
            file_size = os.path.getsize(full_path)
            
            # 创建数据库记录
            pdf_record = PDFGenerationRecord.objects.create(
                user=request.user,
                file_name=file_name,
                file_path=relative_path,
                file_size=file_size,
                content_data={'name': name, 'birth_date': birth_date},
                status='success'
            )
            
            # 扣费（从钱包扣除）
            wallet.withdraw(pdf_price, f"PDF 生成：{file_name}")
            
            # 创建订单记录
            order = Transaction.objects.create(
                user=request.user,
                service_type='pdf_generation',
                service_description=f'生成 PDF：{name}',
                amount=pdf_price,
                quantity=1,
                unit_price=pdf_price,
                pdf_record=pdf_record,
                status='success',
                payment_method='balance',
                paid_at=timezone.now()
            )
            
            # 更新用户统计
            request.user.total_generated += 1
            request.user.total_spent += pdf_price  # pdf_price 已经是 Decimal 类型
            request.user.save()
            
            return Response(
                {
                    'message': 'PDF 生成成功',
                    'pdf_id': str(pdf_record.id),
                    'file_name': file_name,
                    'download_url': f'/media/{relative_path}',
                    'cost': pdf_price,
                    'balance': str(wallet.balance)
                },
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            # 如果失败，删除生成的文件
            if os.path.exists(full_path):
                os.remove(full_path)
            
            return Response(
                {'error': f'PDF 生成失败：{str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PDFHistoryView(APIView):
    """
    获取 PDF 生成历史
    GET /api/pdf/history/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # 获取当前用户的 PDF 记录
        pdf_records = PDFGenerationRecord.objects.filter(
            user=request.user,
            status='success'
        ).order_by('-generated_at')
        
        # 分页
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        total = pdf_records.count()
        pdf_records = pdf_records[start_idx:end_idx]
        
        # 序列化数据
        data = []
        for record in pdf_records:
            data.append({
                'id': str(record.id),
                'file_name': record.file_name,
                'file_size': record.file_size,
                'content_data': record.content_data,
                'download_url': f'/media/{record.file_path}',
                'generated_at': record.generated_at.strftime('%Y-%m-%d %H:%M:%S'),
            })
        
        return Response({
            'count': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size,
            'results': data
        })


class PDFDownloadView(APIView):
    """
    下载 PDF 文件
    GET /api/pdf/download/<pdf_id>/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pdf_id):
        try:
            pdf_record = PDFGenerationRecord.objects.get(
                id=pdf_id,
                user=request.user,
                status='success'
            )
            
            file_path = os.path.join(settings.MEDIA_ROOT, pdf_record.file_path)
            
            if not os.path.exists(file_path):
                return Response(
                    {'error': '文件不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # 返回文件下载链接（实际项目中应该用文件流或重定向到 CDN）
            return Response({
                'file_name': pdf_record.file_name,
                'download_url': f'/media/{pdf_record.file_path}',
                'file_size': pdf_record.file_size
            })
            
        except PDFGenerationRecord.DoesNotExist:
            return Response(
                {'error': '记录不存在'},
                status=status.HTTP_404_NOT_FOUND
            )
