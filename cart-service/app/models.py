from django.db import models
from django.core.validators import MinValueValidator


class Cart(models.Model):
    """Cart - customer_id references Customer in customer-service"""
    customer_id = models.IntegerField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Cart for customer {self.customer_id}"

    def get_total(self):
        total = sum(item.subtotal for item in self.items.all())
        return total

    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """CartItem - book_isbn references Book in book-service"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book_isbn = models.CharField(max_length=13)
    book_title = models.CharField(max_length=300, blank=True)
    book_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['cart', 'book_isbn']

    def __str__(self):
        return f"{self.quantity}x {self.book_isbn}"

    @property
    def subtotal(self):
        return self.book_price * self.quantity
