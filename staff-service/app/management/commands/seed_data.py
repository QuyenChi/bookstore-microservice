"""
Management command để tạo dữ liệu mẫu cho Staff Service.
Chạy: python manage.py seed_data

Tài khoản được tạo:
  Nhân viên (staff):
    - staff1 / password123  (Sales Staff)
    - staff2 / password123  (Inventory Manager)
    - staff3 / password123  (Cashier)
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from app.models import Staff


class Command(BaseCommand):
    help = 'Tạo tài khoản mẫu: nhân viên (staff)'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo tài khoản nhân viên...')

        # ── Nhân viên (Staff) ─────────────────────────────────────────────────
        staff_data = [
            {
                'username': 'staff1',
                'password': 'password123',
                'email': 'staff1@bookstore.com',
                'first_name': 'Lan',
                'last_name': 'Nguyễn',
                'position': 'sales',
                'phone': '0901234567',
            },
            {
                'username': 'staff2',
                'password': 'password123',
                'email': 'staff2@bookstore.com',
                'first_name': 'Hòa',
                'last_name': 'Trần',
                'position': 'inventory',
                'phone': '0912345678',
            },
            {
                'username': 'staff3',
                'password': 'password123',
                'email': 'staff3@bookstore.com',
                'first_name': 'Tuấn',
                'last_name': 'Lê',
                'position': 'cashier',
                'phone': '0923456789',
            },
        ]

        for data in staff_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                }
            )
            if created:
                user.set_password(data['password'])
                user.save()
                Staff.objects.create(
                    user=user,
                    position=data['position'],
                    phone=data['phone'],
                )
                self.stdout.write('  ✓ Nhân viên: {} ({})'.format(data['username'], data['position']))
            else:
                self.stdout.write('  → Đã tồn tại: {}'.format(data['username']))

        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu nhân viên!'))
