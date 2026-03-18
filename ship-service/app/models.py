from django.db import models
from django.utils import timezone


class ShippingMethod(models.Model):
    """Shipping methods available"""
    name = models.CharField(max_length=100)  # Standard, Express, Same Day
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_days = models.IntegerField()  # Estimated delivery days
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.price}VND"


class Shipment(models.Model):
    """Shipment tracking for orders"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed Delivery'),
        ('returned', 'Returned'),
    ]

    order_id = models.IntegerField()  # Reference to order in order-service
    customer_id = models.IntegerField()  # Reference to customer
    shipping_method = models.ForeignKey(ShippingMethod, on_delete=models.CASCADE)
    
    # Addresses
    pickup_address = models.TextField()
    delivery_address = models.TextField()
    
    # Tracking
    tracking_number = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    pickup_date = models.DateTimeField(null=True, blank=True)
    estimated_delivery = models.DateTimeField(null=True, blank=True)
    actual_delivery = models.DateTimeField(null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Shipment {self.tracking_number} - Order {self.order_id}"


class ShipmentUpdate(models.Model):
    """Tracking updates for shipments"""
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='updates')
    status = models.CharField(max_length=20)
    location = models.CharField(max_length=255, blank=True)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Update for {self.shipment.tracking_number} at {self.timestamp}"
