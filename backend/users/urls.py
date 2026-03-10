from django.urls import path
from .views import (
    SendVerificationCodeView,
    RegisterView,
    UserinfoView,
    UserListView,
)

urlpatterns = [
    path('send-code/', SendVerificationCodeView.as_view(), name='send-verification-code'),
    path('register/', RegisterView.as_view(), name='register'),
    path('me/', UserinfoView.as_view(), name='user-info'),
    path('list/', UserListView.as_view(), name='user-list'),
]
