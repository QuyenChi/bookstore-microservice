from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import UserPreference, BookInteraction, Recommendation
from .serializers import (
    UserPreferenceSerializer, BookInteractionSerializer, RecommendationSerializer
)
import requests
from django.conf import settings


def get_customer_info(customer_id):
    """Fetch customer info from customer-service"""
    try:
        r = requests.get(f"{settings.CUSTOMER_SERVICE_URL or 'http://localhost:8001'}/customers/{customer_id}/", timeout=5)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


def get_book_info(isbn):
    """Fetch book info from book-service"""
    try:
        r = requests.get(f"{settings.BOOK_SERVICE_URL or 'http://localhost:8004'}/books/{isbn}/", timeout=5)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


# ─── User Preferences ───────────────────────────────────────────────────────

class UserPreferenceListCreate(APIView):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        if customer_id:
            preferences = UserPreference.objects.filter(customer_id=customer_id)
        else:
            preferences = UserPreference.objects.all()
        return Response(UserPreferenceSerializer(preferences, many=True).data)

    def post(self, request):
        serializer = UserPreferenceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Book Interactions ──────────────────────────────────────────────────────

class BookInteractionListCreate(APIView):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        book_isbn = request.GET.get('book_isbn')
        
        interactions = BookInteraction.objects.all()
        if customer_id:
            interactions = interactions.filter(customer_id=customer_id)
        if book_isbn:
            interactions = interactions.filter(book_isbn=book_isbn)
            
        return Response(BookInteractionSerializer(interactions, many=True).data)

    def post(self, request):
        serializer = BookInteractionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Recommendations ────────────────────────────────────────────────────────

class RecommendationListCreate(APIView):
    def get(self, request):
        customer_id = request.GET.get('customer_id')
        
        recommendations = Recommendation.objects.filter(is_active=True)
        if customer_id:
            recommendations = recommendations.filter(customer_id=customer_id)
            
        return Response(RecommendationSerializer(recommendations, many=True).data)

    def post(self, request):
        serializer = RecommendationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerRecommendations(APIView):
    """Get recommendations for a specific customer"""
    def get(self, request, customer_id):
        recommendations = Recommendation.objects.filter(
            customer_id=customer_id, 
            is_active=True
        ).order_by('-recommendation_score')
        
        # Enrich with book details
        enriched_recommendations = []
        for rec in recommendations:
            rec_data = RecommendationSerializer(rec).data
            book_info = get_book_info(rec.book_isbn)
            if book_info:
                rec_data['book_details'] = book_info
            enriched_recommendations.append(rec_data)
        
        return Response(enriched_recommendations)


