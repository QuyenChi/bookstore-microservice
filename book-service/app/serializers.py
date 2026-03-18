from rest_framework import serializers
from .models import Author, Publisher, Category, Language, BookFormat, Book


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = '__all__'


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = '__all__'


class BookFormatSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookFormat
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    publisher = PublisherSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    language = LanguageSerializer(read_only=True)
    book_format = BookFormatSerializer(read_only=True)
    # Write-only IDs for relationships
    author_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Author.objects.all(), write_only=True, required=False, source='authors'
    )
    publisher_id = serializers.PrimaryKeyRelatedField(
        queryset=Publisher.objects.all(), write_only=True, required=False, source='publisher', allow_null=True
    )
    category_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Category.objects.all(), write_only=True, required=False, source='categories'
    )
    language_id = serializers.PrimaryKeyRelatedField(
        queryset=Language.objects.all(), write_only=True, required=False, source='language', allow_null=True
    )
    book_format_id = serializers.PrimaryKeyRelatedField(
        queryset=BookFormat.objects.all(), write_only=True, required=False, source='book_format', allow_null=True
    )

    class Meta:
        model = Book
        fields = [
            'isbn', 'title', 'description', 'price', 'publication_date', 'pages',
            'stock_quantity', 'image_url', 'created_at', 'updated_at',
            'authors', 'publisher', 'categories', 'language', 'book_format',
            'author_ids', 'publisher_id', 'category_ids', 'language_id', 'book_format_id',
        ]
        read_only_fields = ['created_at', 'updated_at']


class BookListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for book listings"""
    authors = AuthorSerializer(many=True, read_only=True)
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = ['isbn', 'title', 'price', 'stock_quantity', 'image_url', 'created_at',
                  'authors', 'categories']
