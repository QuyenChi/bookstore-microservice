from django.urls import path
from .views import (
    CustomerListCreate, CustomerDetail, CustomerByUsername,
    EmployeeListCreate, EmployeeDetail,
    CustomerLogin, EmployeeLogin,
    CustomerTierListCreate, CustomerTierDetail,
    CustomerUpdateTotalSpent, CustomerGetTier, CustomerSyncTotalSpent,
)

urlpatterns = [
    path('customers/', CustomerListCreate.as_view(), name='customer-list-create'),
    path('customers/<int:pk>/', CustomerDetail.as_view(), name='customer-detail'),
    path('customers/by-username/<str:username>/', CustomerByUsername.as_view(), name='customer-by-username'),
    path('customers/<int:pk>/tier/', CustomerGetTier.as_view(), name='customer-get-tier'),
    path('customers/<int:pk>/update-total/', CustomerUpdateTotalSpent.as_view(), name='customer-update-total'),
    path('customers/<int:pk>/sync-total/', CustomerSyncTotalSpent.as_view(), name='customer-sync-total'),
    path('employees/', EmployeeListCreate.as_view(), name='employee-list-create'),
    path('employees/<int:pk>/', EmployeeDetail.as_view(), name='employee-detail'),
    path('auth/customer/login/', CustomerLogin.as_view(), name='customer-login'),
    path('auth/employee/login/', EmployeeLogin.as_view(), name='employee-login'),
    path('tiers/', CustomerTierListCreate.as_view(), name='tier-list-create'),
    path('tiers/<int:pk>/', CustomerTierDetail.as_view(), name='tier-detail'),
]
