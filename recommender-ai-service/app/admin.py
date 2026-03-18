from django.contrib import admin
from .models import UserPreference, BookInteraction, Recommendation

@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'category', 'preference_score', 'last_updated']
    list_filter = ['category']
    search_fields = ['customer_id']

@admin.register(BookInteraction)
class BookInteractionAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'book_isbn', 'interaction_type', 'rating', 'timestamp']
    list_filter = ['interaction_type', 'timestamp']
    search_fields = ['customer_id', 'book_isbn']

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'book_isbn', 'recommendation_score', 'reason', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['customer_id', 'book_isbn']

# Recommender AI service only handles AI models - Book models removed
