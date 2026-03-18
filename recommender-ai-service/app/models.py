from django.db import models
from django.utils import timezone


class UserPreference(models.Model):
    """Track user reading preferences and behavior"""
    customer_id = models.IntegerField()  # Reference to customer
    category = models.CharField(max_length=100)  # Book category they like
    preference_score = models.FloatField(default=0.0)  # How much they like this category (0-1)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['customer_id', 'category']

    def __str__(self):
        return f"Customer {self.customer_id} - {self.category} ({self.preference_score})"


class BookInteraction(models.Model):
    """Track user interactions with books"""
    INTERACTION_TYPES = [
        ('view', 'Viewed'),
        ('cart', 'Added to Cart'),
        ('purchase', 'Purchased'),
        ('rate', 'Rated'),
        ('review', 'Reviewed'),
    ]

    customer_id = models.IntegerField()  # Reference to customer
    book_isbn = models.CharField(max_length=13)  # Reference to book
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    rating = models.IntegerField(null=True, blank=True)  # Rating if applicable (1-5)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Customer {self.customer_id} - {self.interaction_type} - {self.book_isbn}"


class Recommendation(models.Model):
    """Generated recommendations for users"""
    customer_id = models.IntegerField()  # Reference to customer 
    book_isbn = models.CharField(max_length=13)  # Recommended book
    recommendation_score = models.FloatField()  # How much we recommend this (0-1)
    reason = models.CharField(max_length=200)  # Why we recommend this
    created_at = models.DateTimeField(auto_now_add=True) 
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['customer_id', 'book_isbn']
        ordering = ['-recommendation_score', '-created_at']

    def __str__(self):
        return f"Recommend {self.book_isbn} to Customer {self.customer_id} ({self.recommendation_score})"