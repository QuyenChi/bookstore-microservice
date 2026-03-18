from django.contrib import admin
from .models import Author, Publisher, Category, Language, BookFormat, Book

admin.site.register(Author)
admin.site.register(Publisher)
admin.site.register(Category)
admin.site.register(Language)
admin.site.register(BookFormat)
admin.site.register(Book)
