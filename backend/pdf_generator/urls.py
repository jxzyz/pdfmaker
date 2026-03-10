from django.urls import path
from .views import (
    GeneratePDFView,
    PDFHistoryView,
    PDFDownloadView,
)

urlpatterns = [
    path('generate/', GeneratePDFView.as_view(), name='pdf-generate'),
    path('history/', PDFHistoryView.as_view(), name='pdf-history'),
    path('download/<uuid:pdf_id>/', PDFDownloadView.as_view(), name='pdf-download'),
]
