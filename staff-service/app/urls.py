from django.urls import path
from .views import (
    EmployeeListCreate, EmployeeDetail,
    CustomerLogin, EmployeeLogin,
)

urlpatterns = [
    path('employees/', EmployeeListCreate.as_view(), name='employee-list-create'),
    path('employees/<int:pk>/', EmployeeDetail.as_view(), name='employee-detail'),
    path('auth/customer/login/', CustomerLogin.as_view(), name='customer-login'),
    path('auth/employee/login/', EmployeeLogin.as_view(), name='employee-login'),
]
