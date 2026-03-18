from rest_framework import serializers
from .models import Order, OrderItem, Shipment


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.SerializerMethodField()
    get_subtotal = serializers.SerializerMethodField()
    book = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'book_isbn', 'book_title', 'quantity', 'price', 'subtotal',
                  'get_subtotal', 'book']
        read_only_fields = ['id']

    def get_subtotal(self, obj):
        return obj.get_subtotal()

    def get_get_subtotal(self, obj):
        return obj.get_subtotal()

    def get_book(self, obj):
        return {'title': obj.book_title, 'isbn': obj.book_isbn, 'price': obj.price, 'authors': []}


class ShipmentSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source='order.id', read_only=True)
    get_status_display = serializers.SerializerMethodField()

    class Meta:
        model = Shipment
        fields = [
            'id', 'order_id', 'tracking_number', 'carrier', 'shipped_date',
            'estimated_delivery', 'delivery_date', 'status', 'get_status_display',
        ]
        read_only_fields = ['id']

    def get_get_status_display(self, obj):
        return obj.get_status_display()


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipment = ShipmentSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer_id', 'order_date', 'status', 'get_status_display', 'total_amount',
            'original_total', 'discount_percent', 'discount_amount',
            'shipping_address', 'shipping_city', 'shipping_postal_code',
            'shipping_country', 'notes', 'items', 'shipment',
        ]
        read_only_fields = ['id', 'order_date']


class CreateOrderSerializer(serializers.Serializer):
    """Used to create an order from a customer's cart"""
    customer_id = serializers.IntegerField()
    shipping_address = serializers.CharField()
    shipping_city = serializers.CharField()
    shipping_postal_code = serializers.CharField()
    shipping_country = serializers.CharField(default='Vietnam')
    notes = serializers.CharField(required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(choices=[
        'credit_card', 'debit_card', 'paypal', 'cash', 'bank_transfer'
    ], default='cash')
    carrier = serializers.CharField(default='Vietnam Post')
    
    # Discount fields
    original_total = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, default=0)
    discount_percent = serializers.DecimalField(max_digits=5, decimal_places=2, required=False, default=0)
    discount_amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, default=0)
