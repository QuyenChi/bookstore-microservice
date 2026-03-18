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
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'parent', 'children', 'created_at']

    def get_children(self, obj):
        children = obj.children.all()
        return CategorySerializer(children, many=True).data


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
    author_names = serializers.ReadOnlyField()
    is_available = serializers.ReadOnlyField()
    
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
        queryset=Language.objects.all(), write_only=True, source='language'
    )
    book_format_id = serializers.PrimaryKeyRelatedField(
        queryset=BookFormat.objects.all(), write_only=True, source='book_format'
    )

    class Meta:
        model = Book
        fields = '__all__'


class BookListSerializer(serializers.ModelSerializer):
    """Simplified serializer for book lists"""
    author_names = serializers.ReadOnlyField()
    is_available = serializers.ReadOnlyField()
    publisher_name = serializers.CharField(source='publisher.name', read_only=True)
    format_name = serializers.CharField(source='book_format.name', read_only=True)
    
    class Meta:
        model = Book
        fields = ['isbn', 'title', 'author_names', 'publisher_name', 'price', 
                  'stock_quantity', 'is_available', 'cover_image', 'format_name']