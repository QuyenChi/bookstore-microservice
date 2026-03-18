from django.contrib import admin
from .models import Author, Publisher, Category, Language, BookFormat, Book


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name', 'nationality', 'birth_date', 'created_at']
    list_filter = ['nationality', 'birth_date']
    search_fields = ['name', 'nationality']
    ordering = ['name']


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'country', 'founded_year']
    list_filter = ['country', 'founded_year']
    search_fields = ['name', 'city', 'country']
    ordering = ['name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'created_at']
    list_filter = ['parent']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(BookFormat)
class BookFormatAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']
    ordering = ['name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['isbn', 'title', 'author_names', 'publisher', 'publication_date', 'price', 'stock_quantity', 'is_active']
    list_filter = ['publication_date', 'language', 'book_format', 'is_active', 'categories']
    search_fields = ['isbn', 'title', 'authors__name', 'publisher__name']
    filter_horizontal = ['authors', 'categories']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

    def author_names(self, obj):
        return obj.author_names
    author_names.short_description = 'Authors'