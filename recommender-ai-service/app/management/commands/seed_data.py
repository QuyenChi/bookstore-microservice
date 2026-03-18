"""
Management command để tạo dữ liệu mẫu cho Recommender AI Service.
Chạy: python manage.py seed_data

Dữ liệu được tạo:
  User Preferences - Sở thích người dùng về thể loại sách
  Book Interactions - Tương tác của người dùng với sách
  Sample Recommendations - Gợi ý sách mẫu
"""
from django.core.management.base import BaseCommand
from app.models import UserPreference, BookInteraction, Recommendation
import random


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu: AI recommendations và user preferences'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu recommender AI...')

        # Sample customer IDs (from customer-service)
        customer_ids = [1, 2, 3]  # khachhang1, khachhang2, khachhang3
        categories = ['Văn học', 'Kinh tế', 'Kỹ năng sống', 'Khoa học - Công nghệ', 'Lịch sử', 'Thiếu nhi']
        book_isbns = [
            '9786041172067', '9786041093041', '9786043282801', '9786041145672',
            '9786041058019', '9786045841464', '9786045840337', '9786045841495'
        ]

        # ── User Preferences ──────────────────────────────────────────────────
        for customer_id in customer_ids:
            # Each customer has preferences for 2-3 random categories
            selected_categories = random.sample(categories, random.randint(2, 3))
            for category in selected_categories:
                preference_score = random.uniform(0.6, 1.0)
                UserPreference.objects.get_or_create(
                    customer_id=customer_id,
                    category=category,
                    defaults={'preference_score': preference_score}
                )
                self.stdout.write(f'  ✓ Preference: Customer {customer_id} likes {category} ({preference_score:.2f})')

        # ── Book Interactions ─────────────────────────────────────────────────
        interaction_types = ['view', 'cart', 'purchase', 'rate']
        for customer_id in customer_ids:
            # Each customer has 3-5 random interactions
            for _ in range(random.randint(3, 5)):
                book_isbn = random.choice(book_isbns)
                interaction_type = random.choice(interaction_types)
                rating = random.randint(3, 5) if interaction_type == 'rate' else None
                
                interaction, created = BookInteraction.objects.get_or_create(
                    customer_id=customer_id,
                    book_isbn=book_isbn,
                    interaction_type=interaction_type,
                    defaults={'rating': rating}
                )
                if created:
                    self.stdout.write(f'  ✓ Interaction: Customer {customer_id} {interaction_type} book {book_isbn}')

        # ── Sample Recommendations ────────────────────────────────────────────
        reasons = [
            'Based on your reading history',
            'Other customers also bought',
            'Popular in your favorite category',
            'Highly rated book',
            'New release in your interest area'
        ]
        
        for customer_id in customer_ids:
            # Each customer gets 2-3 recommendations
            recommended_books = random.sample(book_isbns, random.randint(2, 3))
            for book_isbn in recommended_books:
                recommendation_score = random.uniform(0.7, 0.95)
                reason = random.choice(reasons)
                
                recommendation, created = Recommendation.objects.get_or_create(
                    customer_id=customer_id,
                    book_isbn=book_isbn,
                    defaults={
                        'recommendation_score': recommendation_score,
                        'reason': reason
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ Recommendation: {book_isbn} for Customer {customer_id} ({recommendation_score:.2f})')

        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu recommender AI!'))
