"""
Management command để tạo dữ liệu mẫu cho Comment Rate Service.
Chạy: python manage.py seed_data

Dữ liệu mẫu sẽ không tạo trong service này vì phụ thuộc vào 
books và customers từ services khác. Service này chỉ chạy migrations.
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu: comment rate service (placeholder)'

    def handle(self, *args, **options):
        self.stdout.write('Comment Rate Service: Không tạo dữ liệu mẫu - chờ books và customers từ services khác')
        self.stdout.write(self.style.SUCCESS('Hoàn thành setup Comment Rate Service!'))