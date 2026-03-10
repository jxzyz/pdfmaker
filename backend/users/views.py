import random
import string
from django.core.mail import send_mail
from django.core.cache import cache
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer

User = get_user_model()


def generate_verification_code(length=6):
    """生成随机验证码"""
    return ''.join(random.choices(string.digits, k=length))


class SendVerificationCodeView(APIView):
    """
    发送邮箱验证码
    POST /api/users/send-code/
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': '请输入邮箱地址'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 检查邮箱是否已被注册
        if User.objects.filter(email=email).exists():
            return Response(
                {'error': '该邮箱已被注册'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 生成验证码
        code = generate_verification_code()
        
        # 保存到缓存，5 分钟有效
        cache_key = f'email_verify_{email}'
        cache.set(cache_key, code, 300)
        
        # 发送邮件
        try:
            send_mail(
                'PDFMaker 注册验证码',
                f'您的验证码是：{code}\n验证码 5 分钟内有效。',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
            return Response(
                {'message': '验证码已发送，请查收邮箱'},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'error': f'邮件发送失败：{str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RegisterView(APIView):
    """
    用户注册
    POST /api/users/register/
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            username = serializer.validated_data.get('username', email.split('@')[0])
            verification_code = serializer.validated_data.get('verification_code')
            
            # 验证验证码
            cache_key = f'email_verify_{email}'
            stored_code = cache.get(cache_key)
            
            if not stored_code or stored_code != verification_code:
                return Response(
                    {'error': '验证码错误或已过期'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # 创建用户
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            
            # 自动创建钱包
            from users.models import Wallet
            Wallet.objects.create(user=user)
            
            # 删除已使用的验证码
            cache.delete(cache_key)
            
            # 生成 JWT token
            refresh = RefreshToken.for_user(user)
            
            return Response(
                {
                    'message': '注册成功',
                    'user': UserSerializer(user).data,
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class UserinfoView(APIView):
    """
    获取当前用户信息
    GET /api/users/me/
    """
    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        
        # 获取钱包余额
        wallet = user.get_wallet()
        data = serializer.data
        data['balance'] = str(wallet.balance)
        
        return Response(data)


class UserListView(APIView):
    """
    用户列表（仅管理员）
    GET /api/users/list/
    """
    def get(self, request):
        # 检查是否为管理员
        if not request.user.is_staff:
            return Response(
                {'error': '权限不足'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
