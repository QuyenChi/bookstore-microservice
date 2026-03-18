from django.urls import path
from .views import (
    UserPreferenceListCreate,
    BookInteractionListCreate,
    RecommendationListCreate,
    CustomerRecommendations,
)

urlpatterns = [
    path('preferences/', UserPreferenceListCreate.as_view(), name='preference-list-create'),
    path('interactions/', BookInteractionListCreate.as_view(), name='interaction-list-create'),
    path('recommendations/', RecommendationListCreate.as_view(), name='recommendation-list-create'),
    path('recommendations/<int:customer_id>/', CustomerRecommendations.as_view(), name='customer-recommendations'),
]
