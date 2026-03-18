from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import requests


class Customer(models.Model):
    """Customer model - extends User for customer-specific fields"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, default='Vietnam')
    date_of_birth = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Tier fields
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    current_tier = models.ForeignKey('CustomerTier', on_delete=models.SET_NULL, null=True, blank=True, related_name='customers')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.user.email}"

    def save(self, *args, **kwargs):
        """Auto-create cart when customer is created"""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            self.create_cart()

    def create_cart(self):
        """Create cart for this customer via cart-service API"""
        try:
            import os
            cart_service_url = os.environ.get('CART_SERVICE_URL', 'http://localhost:8006')
            response = requests.post(f'{cart_service_url}/carts/', {
                'customer_id': self.user.id,
                'customer_username': self.user.username
            })
            if response.status_code == 201:
                print(f"Cart created for customer {self.user.username}")
            else:
                print(f"Failed to create cart for customer {self.user.username}")
        except Exception as e:
            print(f"Error creating cart: {e}")

    def update_tier(self):
        """Update customer tier based on total spent"""
        if not CustomerTier.objects.exists():
            return None
        
        # Find the highest tier the customer qualifies for
        applicable_tier = CustomerTier.objects.filter(
            min_total_spent__lte=self.total_spent
        ).order_by('-min_total_spent').first()
        
        if applicable_tier and applicable_tier != self.current_tier:
            self.current_tier = applicable_tier
            self.save()
        
        return self.current_tier


class CustomerTier(models.Model):
    """Customer tier for discount system"""
    tier_name = models.CharField(max_length=50, unique=True)
    min_total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # 0-100
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['min_total_spent']

    def __str__(self):
        return f"{self.tier_name} ({self.discount_percent}% off)"


class Employee(models.Model):
    """Employee model for customer service - used for authentication"""
    POSITION_CHOICES = [
        ('manager', 'Manager'),
        ('sales', 'Sales Staff'),
        ('inventory', 'Inventory Manager'),
        ('cashier', 'Cashier'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    position = models.CharField(max_length=50, choices=POSITION_CHOICES, default='sales')
    hire_date = models.DateField(default=timezone.now)
    phone = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        ordering = ['hire_date']

    def __str__(self):
        return f"{self.user.username} - {self.get_position_display()}"
