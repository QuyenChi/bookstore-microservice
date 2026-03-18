from django.urls import path
from .views import OrderListCreate, OrderDetail, ShipmentCreate, ShipmentUpdate, ShipmentDetail

urlpatterns = [
    path('orders/', OrderListCreate.as_view(), name='order-list-create'),
    path('orders/<int:pk>/', OrderDetail.as_view(), name='order-detail'),
    path('shipments/', ShipmentCreate.as_view(), name='shipment-create'),
    path('shipments/<int:pk>/', ShipmentDetail.as_view(), name='shipment-detail'),
    path('shipments/<int:pk>/status/', ShipmentUpdate.as_view(), name='shipment-update'),
]
