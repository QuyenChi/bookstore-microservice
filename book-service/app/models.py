from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Author(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)
    nationality = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Publisher(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Language(models.Model):
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class BookFormat(models.Model):
    FORMAT_CHOICES = [
        ('hardcover', 'Hardcover'),
        ('paperback', 'Paperback'),
        ('ebook', 'E-book'),
        ('audiobook', 'Audiobook'),
    ]
    format_type = models.CharField(max_length=20, choices=FORMAT_CHOICES, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['format_type']

    def __str__(self):
        return self.get_format_type_display()


class Book(models.Model):
    isbn = models.CharField(max_length=13, unique=True, primary_key=True)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(Decimal('0.01'))])
    publication_date = models.DateField(blank=True, null=True)
    pages = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(1)])
    stock_quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    image_url = models.URLField(blank=True, null=True)

    authors = models.ManyToManyField(Author, related_name='books', blank=True)
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True,
                                  blank=True, related_name='books')
    categories = models.ManyToManyField(Category, related_name='books', blank=True)
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True,
                                 blank=True, related_name='books')
    book_format = models.ForeignKey(BookFormat, on_delete=models.SET_NULL, null=True,
                                    blank=True, related_name='books')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} (ISBN: {self.isbn})"

    def is_in_stock(self):
        return self.stock_quantity > 0
