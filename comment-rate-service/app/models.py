from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    """Review — book_isbn references Book in book-service, customer_id references Customer in customer-service"""
    book_isbn = models.CharField(max_length=13)
    customer_id = models.IntegerField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, null=True)
    review_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['customer_id', 'book_isbn']
        ordering = ['-review_date']

    def __str__(self):
        return f"Customer {self.customer_id} - ISBN {self.book_isbn} ({self.rating}/5)"
