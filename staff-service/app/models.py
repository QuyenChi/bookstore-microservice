from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Staff(models.Model):
    """Staff model - extends User for staff-specific fields"""
    POSITION_CHOICES = [
        ('sales', 'Sales Staff'),
        ('inventory', 'Inventory Manager'),
        ('cashier', 'Cashier'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    hire_date = models.DateField(default=timezone.now)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        ordering = ['hire_date']

    def __str__(self):
        return f"{self.user.username} - {self.get_position_display()}"
