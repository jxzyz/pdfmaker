from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from django.utils import timezone
from decimal import Decimal

from users.models import Wallet
from transactions.models import Transaction, TransactionLog, Recharge


class WalletView(APIView):
    """
    获取钱包余额
    GET /api/wallet/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        wallet = request.user.get_wallet()
        
        return Response({
            'balance': str(wallet.balance),
            'frozen_balance': str(wallet.frozen_balance),
            'total_recharged': str(wallet.total_recharged),
            'total_consumed': str(wallet.total_consumed),
            'updated_at': wallet.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        })


class TransactionLogView(APIView):
    """
    获取资金流水记录
    GET /api/wallet/transaction-logs/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        wallet = request.user.get_wallet()
        logs = wallet.transaction_logs.all().order_by('-created_at')
        
        # 分页
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        total = logs.count()
        logs = logs[start_idx:end_idx]
        
        data = []
        for log in logs:
            data.append({
                'id': str(log.id),
                'type': log.get_type_display(),
                'amount': str(log.amount),
                'balance_after': str(log.balance_after),
                'description': log.description,
                'created_at': log.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            })
        
        return Response({
            'count': total,
            'page': page,
            'page_size': page_size,
            'results': data
        })


class OrderHistoryView(APIView):
    """
    获取订单历史
    GET /api/wallet/orders/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        orders = Transaction.objects.filter(
            user=request.user
        ).order_by('-created_at')
        
        # 分页
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        total = orders.count()
        orders = orders[start_idx:end_idx]
        
        data = []
        for order in orders:
            data.append({
                'id': str(order.id),
                'order_no': order.order_no,
                'service_type': order.get_service_type_display(),
                'service_description': order.service_description,
                'amount': str(order.amount),
                'quantity': order.quantity,
                'unit_price': str(order.unit_price),
                'payment_method': order.get_payment_method_display(),
                'status': order.get_status_display(),
                'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'paid_at': order.paid_at.strftime('%Y-%m-%d %H:%M:%S') if order.paid_at else None,
            })
        
        return Response({
            'count': total,
            'page': page,
            'page_size': page_size,
            'results': data
        })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def recharge_request(request):
    """
    发起充值请求（预留微信支付接口）
    POST /api/wallet/recharge/
    """
    amount = request.data.get('amount')
    payment_method = request.data.get('payment_method', 'wechat')
    
    if not amount:
        return Response(
            {'error': '请输入充值金额'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("充值金额必须大于 0")
    except Exception as e:
        return Response(
            {'error': f'金额格式错误：{str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 创建充值记录
    recharge = Recharge.objects.create(
        user=request.user,
        amount=amount,
        payment_method=payment_method
    )
    
    # TODO: 这里需要调用微信支付接口生成支付二维码
    # 目前仅返回充值单号，实际项目中需要返回支付二维码或支付链接
    
    return Response({
        'message': '充值请求已创建',
        'recharge_no': recharge.recharge_no,
        'amount': str(amount),
        'payment_method': payment_method,
        'status': 'pending',
        'note': '原型阶段暂不实现真实支付，仅演示流程'
    }, status=status.HTTP_201_CREATED)
