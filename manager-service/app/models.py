from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Manager(models.Model):
    """Manager model - extends User for manager-specific fields"""
    ROLE_CHOICES = [
        ('general_manager', 'General Manager'),
        ('sales_manager', 'Sales Manager'),
        ('inventory_manager', 'Inventory Manager'),
        ('store_manager', 'Store Manager'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='manager_profile')
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='store_manager')
    hire_date = models.DateField(default=timezone.now)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ['hire_date']

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
