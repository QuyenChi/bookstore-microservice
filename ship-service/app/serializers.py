from rest_framework import serializers
from .models import ShippingMethod, Shipment, ShipmentUpdate


class ShippingMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingMethod
        fields = ['id', 'name', 'description', 'price', 'estimated_days', 'created_at']
        read_only_fields = ['id', 'created_at']


class ShipmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShipmentUpdate
        fields = ['id', 'shipment', 'status', 'location', 'message', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class ShipmentSerializer(serializers.ModelSerializer):
    updates = ShipmentUpdateSerializer(many=True, read_only=True)
    shipping_method = ShippingMethodSerializer(read_only=True)
    shipping_method_id = serializers.PrimaryKeyRelatedField(
        queryset=ShippingMethod.objects.all(),
        source='shipping_method',
        write_only=True,
    )
    
    class Meta:
        model = Shipment
        fields = ['id', 'order_id', 'customer_id', 'shipping_method', 'shipping_method_id',
                  'pickup_address', 'delivery_address', 'tracking_number', 'status',
                  'created_at', 'pickup_date', 'estimated_delivery', 'actual_delivery',
                  'notes', 'updates']
        read_only_fields = ['id', 'tracking_number', 'created_at', 'pickup_date',
                            'estimated_delivery', 'actual_delivery', 'updates']
