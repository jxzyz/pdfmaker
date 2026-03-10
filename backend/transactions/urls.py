from django.urls import path
from .views import (
    WalletView,
    TransactionLogView,
    OrderHistoryView,
    recharge_request,
)

urlpatterns = [
    path('', WalletView.as_view(), name='wallet'),
    path('transaction-logs/', TransactionLogView.as_view(), name='transaction-logs'),
    path('orders/', OrderHistoryView.as_view(), name='order-history'),
    path('recharge/', recharge_request, name='recharge-request'),
]
