"""
Management command để tạo dữ liệu mẫu cho Ship Service.
Chạy: python manage.py seed_data

Dữ liệu được tạo:
  Phương thức vận chuyển:
    - Standard Shipping
    - Express Shipping  
    - Same Day Delivery
"""
from django.core.management.base import BaseCommand
from app.models import ShippingMethod


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu: phương thức vận chuyển'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu vận chuyển...')

        # ── Phương thức vận chuyển ────────────────────────────────────────────
        shipping_methods = [
            {
                'name': 'Standard Shipping',
                'description': 'Giao hàng tiêu chuẩn trong 3-5 ngày',
                'price': 30000,  # 30,000 VND
                'estimated_days': 4,
            },
            {
                'name': 'Express Shipping',
                'description': 'Giao hàng nhanh trong 1-2 ngày',
                'price': 50000,  # 50,000 VND
                'estimated_days': 2,
            },
            {
                'name': 'Same Day Delivery',
                'description': 'Giao hàng trong ngày (chỉ áp dụng nội thành)',
                'price': 80000,  # 80,000 VND
                'estimated_days': 1,
            },
        ]

        for data in shipping_methods:
            method, created = ShippingMethod.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Phương thức: {method.name} - {method.price}VND')
            else:
                self.stdout.write(f'  → Đã tồn tại: {method.name}')

        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu vận chuyển!'))