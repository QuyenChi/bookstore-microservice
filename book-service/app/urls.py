from django.urls import path
from .views import (
    AuthorListCreate, PublisherListCreate, CategoryListCreate,
    LanguageListCreate, BookFormatListCreate,
    BookListCreate, BookDetail, BookStockUpdate,
)

urlpatterns = [
    path('authors/', AuthorListCreate.as_view(), name='author-list-create'),
    path('publishers/', PublisherListCreate.as_view(), name='publisher-list-create'),
    path('categories/', CategoryListCreate.as_view(), name='category-list-create'),
    path('languages/', LanguageListCreate.as_view(), name='language-list-create'),
    path('formats/', BookFormatListCreate.as_view(), name='format-list-create'),
    path('books/', BookListCreate.as_view(), name='book-list-create'),
    path('books/<str:isbn>/', BookDetail.as_view(), name='book-detail'),
    path('books/<str:isbn>/stock/', BookStockUpdate.as_view(), name='book-stock-update'),
]
