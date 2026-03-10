from rest_framework import serializers
from django.contrib.auth import get_user_model
from users.models import Wallet

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""
    balance = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'avatar',
            'is_verified', 'total_generated', 'total_spent',
            'balance', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_generated', 'total_spent', 'created_at', 'updated_at'
        ]
    
    def get_balance(self, obj):
        try:
            wallet = Wallet.objects.get(user=obj)
            return str(wallet.balance)
        except Wallet.DoesNotExist:
            return '0.00'


class RegisterSerializer(serializers.Serializer):
    """用户注册序列化器"""
    email = serializers.EmailField(required=True, write_only=True)
    username = serializers.CharField(max_length=150, required=False)
    password = serializers.CharField(write_only=True, min_length=6)
    verification_code = serializers.CharField(write_only=True, required=True)
    
    def validate_email(self, value):
        """检查邮箱是否已被注册"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value
    
    def validate_password(self, value):
        """密码强度验证"""
        if len(value) < 6:
            raise serializers.ValidationError("密码长度至少 6 位")
        return value
