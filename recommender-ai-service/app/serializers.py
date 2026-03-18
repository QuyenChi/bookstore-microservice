from rest_framework import serializers
from .models import UserPreference, BookInteraction, Recommendation


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = ['id', 'customer_id', 'category', 'preference_score', 'last_updated']
        read_only_fields = ['id', 'last_updated']


class BookInteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookInteraction
        fields = ['id', 'customer_id', 'book_isbn', 'interaction_type', 'rating', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class RecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = ['id', 'customer_id', 'book_isbn', 'recommendation_score', 'reason',
                  'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
