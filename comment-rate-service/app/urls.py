from django.urls import path
from . import views

urlpatterns = [
    path('reviews/', views.ReviewListCreate.as_view()),
    path('reviews/<int:pk>/', views.ReviewDetail.as_view()),
]
