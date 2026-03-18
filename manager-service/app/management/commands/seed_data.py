"""
Management command để tạo dữ liệu mẫu cho Manager Service.
Chạy: python manage.py seed_data

Tài khoản được tạo:
  Quản lý (manager):
    - manager1 / password123  (General Manager)
    - manager2 / password123  (Sales Manager)
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from app.models import Manager


class Command(BaseCommand):
    help = 'Tạo tài khoản mẫu: quản lý (manager)'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo tài khoản quản lý...')

        # ── Quản lý (Manager) ─────────────────────────────────────────────────
        managers_data = [
            {
                'username': 'manager1',
                'password': 'password123',
                'email': 'manager1@bookstore.com',
                'first_name': 'Minh',
                'last_name': 'Nguyễn',
                'role': 'general_manager',
                'phone': '0901234567',
                'department': 'Executive',
            },
            {
                'username': 'manager2',
                'password': 'password123',
                'email': 'manager2@bookstore.com',
                'first_name': 'Hoa',
                'last_name': 'Trần',
                'role': 'sales_manager',
                'phone': '0912345678',
                'department': 'Sales',
            },
        ]

        for data in managers_data:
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
                Manager.objects.create(
                    user=user,
                    role=data['role'],
                    phone=data['phone'],
                    department=data.get('department'),
                )
                self.stdout.write('  ✓ Quản lý: {} ({})'.format(data['username'], data['role']))
            else:
                self.stdout.write('  → Đã tồn tại: {}'.format(data['username']))

        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu quản lý!'))

        # ── Admin superuser ────────────────────────────────────────────────────
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@bookstore.com',
                password='admin123',
            )
            self.stdout.write('  ✓ Superuser: admin / admin123  (Django Admin)')
        else:
            self.stdout.write('  → Đã tồn tại: admin')

        self.stdout.write(self.style.SUCCESS('\nTài khoản mẫu đã được tạo thành công!'))
        self.stdout.write('')
        self.stdout.write('  ┌─────────────────────────────────────────────────────┐')
        self.stdout.write('  │              THÔNG TIN ĐĂNG NHẬP                   │')
        self.stdout.write('  ├─────────────────────────────────────────────────────┤')
        self.stdout.write('  │  NHÂN VIÊN                                          │')
        self.stdout.write('  │    nhanvien1 / password123  (Manager)               │')
        self.stdout.write('  │    nhanvien2 / password123  (Sales)                 │')
        self.stdout.write('  │  KHÁCH HÀNG                                         │')
        self.stdout.write('  │    khachhang1 / password123                         │')
        self.stdout.write('  │    khachhang2 / password123                         │')
        self.stdout.write('  │    khachhang3 / password123                         │')
        self.stdout.write('  │  DJANGO ADMIN                                       │')
        self.stdout.write('  │    admin / admin123  → http://localhost:8001/admin/ │')
        self.stdout.write('  └─────────────────────────────────────────────────────┘')
