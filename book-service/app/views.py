from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Author, Publisher, Category, Language, BookFormat, Book
from .serializers import (
    AuthorSerializer, PublisherSerializer, CategorySerializer,
    LanguageSerializer, BookFormatSerializer,
    BookSerializer, BookListSerializer,
)


# ─── Author ──────────────────────────────────────────────────────────────────

class AuthorListCreate(APIView):
    def get(self, request):
        authors = Author.objects.all()
        return Response(AuthorSerializer(authors, many=True).data)

    def post(self, request):
        serializer = AuthorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Publisher ────────────────────────────────────────────────────────────────

class PublisherListCreate(APIView):
    def get(self, request):
        publishers = Publisher.objects.all()
        return Response(PublisherSerializer(publishers, many=True).data)

    def post(self, request):
        serializer = PublisherSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Category ─────────────────────────────────────────────────────────────────

class CategoryListCreate(APIView):
    def get(self, request):
        categories = Category.objects.all()
        return Response(CategorySerializer(categories, many=True).data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Language ─────────────────────────────────────────────────────────────────

class LanguageListCreate(APIView):
    def get(self, request):
        languages = Language.objects.all()
        return Response(LanguageSerializer(languages, many=True).data)

    def post(self, request):
        serializer = LanguageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── BookFormat ───────────────────────────────────────────────────────────────

class BookFormatListCreate(APIView):
    def get(self, request):
        formats = BookFormat.objects.all()
        return Response(BookFormatSerializer(formats, many=True).data)

    def post(self, request):
        serializer = BookFormatSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Book ─────────────────────────────────────────────────────────────────────

class BookListCreate(APIView):
    def get(self, request):
        query = request.GET.get('q', '')
        category_id = request.GET.get('category')
        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')
        in_stock = request.GET.get('in_stock')

        books = Book.objects.all()

        if query:
            books = books.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(isbn__icontains=query) |
                Q(authors__name__icontains=query)
            ).distinct()

        if category_id:
            books = books.filter(categories__id=category_id)

        if min_price:
            books = books.filter(price__gte=min_price)

        if max_price:
            books = books.filter(price__lte=max_price)

        if in_stock == 'true':
            books = books.filter(stock_quantity__gt=0)

        serializer = BookListSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookDetail(APIView):
    def get_object(self, isbn):
        try:
            return Book.objects.get(isbn=isbn)
        except Book.DoesNotExist:
            return None

    def get(self, request, isbn):
        book = self.get_object(isbn)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(BookSerializer(book).data)

    def put(self, request, isbn):
        book = self.get_object(isbn)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, isbn):
        book = self.get_object(isbn)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookStockUpdate(APIView):
    """PATCH endpoint to adjust stock quantity (e.g. after order placed)"""

    def patch(self, request, isbn):
        try:
            book = Book.objects.get(isbn=isbn)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)

        delta = request.data.get('delta')  # positive = add, negative = subtract
        if delta is None:
            return Response({'error': 'delta is required'}, status=status.HTTP_400_BAD_REQUEST)

        book.stock_quantity = max(0, book.stock_quantity + int(delta))
        book.save()
        return Response({'isbn': isbn, 'stock_quantity': book.stock_quantity})



