from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from app.models import Author, Publisher, Category, Language, BookFormat, Book


class Command(BaseCommand):
    help = 'Creates sample data for catalog service'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data for catalog...')

        # Create Languages
        english, _ = Language.objects.get_or_create(name='English', code='en')
        vietnamese, _ = Language.objects.get_or_create(name='Vietnamese', code='vi')
        french, _ = Language.objects.get_or_create(name='French', code='fr')
        spanish, _ = Language.objects.get_or_create(name='Spanish', code='es')

        # Create Book Formats
        hardcover, _ = BookFormat.objects.get_or_create(name='Hardcover')
        paperback, _ = BookFormat.objects.get_or_create(name='Paperback')
        ebook, _ = BookFormat.objects.get_or_create(name='eBook')
        audiobook, _ = BookFormat.objects.get_or_create(name='Audiobook')

        # Create Categories
        fiction, _ = Category.objects.get_or_create(name='Fiction', description='Fictional works')
        non_fiction, _ = Category.objects.get_or_create(name='Non-Fiction', description='Non-fictional works')
        science_fiction, _ = Category.objects.get_or_create(name='Science Fiction', parent=fiction)
        romance, _ = Category.objects.get_or_create(name='Romance', parent=fiction)
        mystery, _ = Category.objects.get_or_create(name='Mystery', parent=fiction)
        biography, _ = Category.objects.get_or_create(name='Biography', parent=non_fiction)
        history, _ = Category.objects.get_or_create(name='History', parent=non_fiction)
        technology, _ = Category.objects.get_or_create(name='Technology', parent=non_fiction)

        # Create Publishers
        penguin, _ = Publisher.objects.get_or_create(
            name='Penguin Random House',
            defaults={
                'address': '1745 Broadway',
                'city': 'New York',
                'country': 'USA',
                'website': 'https://www.penguinrandomhouse.com',
                'founded_year': 1927
            }
        )
        
        harpercollins, _ = Publisher.objects.get_or_create(
            name='HarperCollins',
            defaults={
                'address': '195 Broadway',
                'city': 'New York',
                'country': 'USA',
                'website': 'https://www.harpercollins.com',
                'founded_year': 1989
            }
        )

        macmillan, _ = Publisher.objects.get_or_create(
            name='Macmillan Publishers',
            defaults={
                'address': '120 Broadway',
                'city': 'New York',
                'country': 'USA',
                'website': 'https://www.macmillan.com',
                'founded_year': 1843
            }
        )

        # Create Authors
        j_k_rowling, _ = Author.objects.get_or_create(
            name='J.K. Rowling',
            defaults={
                'bio': 'British author, best known for the Harry Potter series',
                'birth_date': date(1965, 7, 31),
                'nationality': 'British',
                'website': 'https://www.jkrowling.com'
            }
        )

        george_orwell, _ = Author.objects.get_or_create(
            name='George Orwell',
            defaults={
                'bio': 'English novelist and essayist, journalist and critic',
                'birth_date': date(1903, 6, 25),
                'death_date': date(1950, 1, 21),
                'nationality': 'British'
            }
        )

        jane_austen, _ = Author.objects.get_or_create(
            name='Jane Austen',
            defaults={
                'bio': 'English novelist known for her wit and social commentary',
                'birth_date': date(1775, 12, 16),
                'death_date': date(1817, 7, 18),
                'nationality': 'British'
            }
        )

        agatha_christie, _ = Author.objects.get_or_create(
            name='Agatha Christie',
            defaults={
                'bio': 'English writer known for her detective novels',
                'birth_date': date(1890, 9, 15),
                'death_date': date(1976, 1, 12),
                'nationality': 'British'
            }
        )

        stephen_king, _ = Author.objects.get_or_create(
            name='Stephen King',
            defaults={
                'bio': 'American author of horror, supernatural fiction, suspense, and fantasy novels',
                'birth_date': date(1947, 9, 21),
                'nationality': 'American',
                'website': 'https://stephenking.com'
            }
        )

        # Create Books
        books_data = [
            {
                'isbn': '9780439708180',
                'title': 'Harry Potter and the Sorcerer\'s Stone',
                'description': 'The first book in the Harry Potter series',
                'authors': [j_k_rowling],
                'publisher': penguin,
                'publication_date': date(1997, 6, 26),
                'categories': [fiction, science_fiction],
                'language': english,
                'book_format': hardcover,
                'pages': 309,
                'price': 25.99,
                'stock_quantity': 50,
                'cover_image': 'https://example.com/harry-potter-1.jpg'
            },
            {
                'isbn': '9780451524935',
                'title': '1984',
                'description': 'A dystopian social science fiction novel',
                'authors': [george_orwell],
                'publisher': penguin,
                'publication_date': date(1949, 6, 8),
                'categories': [fiction, science_fiction],
                'language': english,
                'book_format': paperback,
                'pages': 328,
                'price': 15.99,
                'stock_quantity': 75,
                'cover_image': 'https://example.com/1984.jpg'
            },
            {
                'isbn': '9780141439518',
                'title': 'Pride and Prejudice',
                'description': 'A romantic novel of manners',
                'authors': [jane_austen],
                'publisher': penguin,
                'publication_date': date(1813, 1, 28),
                'categories': [fiction, romance],
                'language': english,
                'book_format': paperback,
                'pages': 432,
                'price': 12.99,
                'stock_quantity': 30,
                'cover_image': 'https://example.com/pride-prejudice.jpg'
            },
            {
                'isbn': '9780062073563',
                'title': 'And Then There Were None',
                'description': 'A mystery novel about ten strangers on a remote island',
                'authors': [agatha_christie],
                'publisher': harpercollins,
                'publication_date': date(1939, 11, 6),
                'categories': [fiction, mystery],
                'language': english,
                'book_format': hardcover,
                'pages': 264,
                'price': 22.99,
                'stock_quantity': 40,
                'cover_image': 'https://example.com/and-then-there-were-none.jpg'
            },
            {
                'isbn': '9781501142970',
                'title': 'The Shining',
                'description': 'A horror novel about a family in an isolated hotel',
                'authors': [stephen_king],
                'publisher': penguin,
                'publication_date': date(1977, 1, 28),
                'categories': [fiction],
                'language': english,
                'book_format': paperback,
                'pages': 447,
                'price': 18.99,
                'stock_quantity': 25,
                'cover_image': 'https://example.com/the-shining.jpg'
            },
            {
                'isbn': '9780439139595',
                'title': 'Harry Potter and the Chamber of Secrets',
                'description': 'The second book in the Harry Potter series',
                'authors': [j_k_rowling],
                'publisher': penguin,
                'publication_date': date(1998, 7, 2),
                'categories': [fiction, science_fiction],
                'language': english,
                'book_format': ebook,
                'pages': 341,
                'price': 19.99,
                'stock_quantity': 100,
                'cover_image': 'https://example.com/harry-potter-2.jpg'
            }
        ]

        for book_data in books_data:
            authors = book_data.pop('authors')
            categories = book_data.pop('categories')
            
            book, created = Book.objects.get_or_create(
                isbn=book_data['isbn'],
                defaults=book_data
            )
            
            if created:
                book.authors.set(authors)
                book.categories.set(categories)
                book.save()
                self.stdout.write(f'Created book: {book.title}')
            else:
                self.stdout.write(f'Book already exists: {book.title}')

        self.stdout.write(self.style.SUCCESS('Successfully created catalog sample data!'))