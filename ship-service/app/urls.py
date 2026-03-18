from django.urls import path
from .views import ShippingMethodList, ShipmentListCreate, ShipmentDetail, ShipmentStatusUpdate

urlpatterns = [
    path('shipping-methods/', ShippingMethodList.as_view(), name='shipping-method-list'),
    path('shipments/', ShipmentListCreate.as_view(), name='shipment-list-create'),
    path('shipments/<str:pk>/', ShipmentDetail.as_view(), name='shipment-detail'),
    path('shipments/<int:shipment_id>/updates/', ShipmentStatusUpdate.as_view(), name='shipment-status-update'),
]
