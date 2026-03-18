from django.contrib import admin
from .models import ShippingMethod, Shipment, ShipmentUpdate

@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'estimated_days']
    search_fields = ['name']

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ['tracking_number', 'order_id', 'status', 'customer_id', 'created_at']
    list_filter = ['status', 'shipping_method']
    search_fields = ['tracking_number', 'order_id']

@admin.register(ShipmentUpdate)
class ShipmentUpdateAdmin(admin.ModelAdmin):
    list_display = ['shipment', 'status', 'location', 'timestamp']
    list_filter = ['status', 'timestamp']

# Ship service only handles shipping - Cart models removed
