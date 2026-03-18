from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.PaymentListCreate.as_view()),
    path('payments/<int:pk>/', views.PaymentDetail.as_view()),
]
