"""
Management command để tạo dữ liệu mẫu cho Customer Service.
Chạy: python manage.py seed_data

Tài khoản được tạo:
  Khách hàng (customer):
    - khachhang1 / password123
    - khachhang2 / password123
    - khachhang3 / password123
  Nhân viên (employee):
    - nhanvien1 / password123 (Manager)
    - nhanvien2 / password123 (Sales)

Customer Tiers:
  - Bronze: 0 VND (0% discount)
  - Silver: 500,000 VND (5% discount)
  - Gold: 2,000,000 VND (10% discount)
  - Platinum: 5,000,000 VND (15% discount)
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from app.models import Customer, Employee, CustomerTier


class Command(BaseCommand):
    help = 'Tạo tài khoản mẫu: khách hàng và nhân viên'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu mẫu...')

        # ── Customer Tiers ───────────────────────────────────────────────────────
        tiers_data = [
            {
                'tier_name': 'Bronze',
                'min_total_spent': 0,
                'discount_percent': 0,
                'description': 'Khách hàng mới - Discount mặc định',
            },
            {
                'tier_name': 'Silver',
                'min_total_spent': 500000,
                'discount_percent': 5,
                'description': 'Mua từ 500,000 VND - Giảm 5%',
            },
            {
                'tier_name': 'Gold',
                'min_total_spent': 2000000,
                'discount_percent': 10,
                'description': 'Mua từ 2,000,000 VND - Giảm 10%',
            },
            {
                'tier_name': 'Platinum',
                'min_total_spent': 5000000,
                'discount_percent': 15,
                'description': 'Mua từ 5,000,000 VND - Giảm 15%',
            },
        ]

        for data in tiers_data:
            tier, created = CustomerTier.objects.get_or_create(
                tier_name=data['tier_name'],
                defaults=data
            )
            if created:
                self.stdout.write('  ✓ Tier: {} ({}% discount)'.format(data['tier_name'], data['discount_percent']))
            else:
                self.stdout.write('  → Đã tồn tại: {}'.format(data['tier_name']))

        # Assign default Bronze tier to existing customers without tier
        bronze_tier = CustomerTier.objects.get(tier_name='Bronze')
        for customer in Customer.objects.filter(current_tier__isnull=True):
            customer.current_tier = bronze_tier
            customer.save()
            self.stdout.write('  → Gán Bronze tier cho: {}'.format(customer.user.username))

        # ── Nhân viên ────────────────────────────────────────────────────────────
        employees_data = [
            {
                'username': 'nhanvien1',
                'password': 'password123',
                'email': 'nhanvien1@bookstore.com',
                'first_name': 'Hùng',
                'last_name': 'Nguyễn',
                'phone': '0911111111',
                'position': 'manager',
            },
            {
                'username': 'nhanvien2',
                'password': 'password123',
                'email': 'nhanvien2@bookstore.com',
                'first_name': 'Lan',
                'last_name': 'Trần',
                'phone': '0922222222',
                'position': 'sales',
            },
        ]

        for data in employees_data:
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
                Employee.objects.create(
                    user=user,
                    phone=data['phone'],
                    position=data['position'],
                )
                self.stdout.write('  ✓ Nhân viên: {}'.format(data['username']))
            else:
                self.stdout.write('  → Đã tồn tại: {}'.format(data['username']))

        # ── Khách hàng ────────────────────────────────────────────────────────
        customers_data = [
            {
                'username': 'khachhang1',
                'password': 'password123',
                'email': 'khachhang1@gmail.com',
                'first_name': 'Lan',
                'last_name': 'Phạm',
                'phone': '0933445566',
                'address': '123 Nguyễn Trãi',
                'city': 'Hà Nội',
                'postal_code': '100000',
                'country': 'Vietnam',
            },
            {
                'username': 'khachhang2',
                'password': 'password123',
                'email': 'khachhang2@gmail.com',
                'first_name': 'Tuấn',
                'last_name': 'Lê',
                'phone': '0944556677',
                'address': '456 Lê Văn Sỹ',
                'city': 'TP. Hồ Chí Minh',
                'postal_code': '700000',
                'country': 'Vietnam',
            },
            {
                'username': 'khachhang3',
                'password': 'password123',
                'email': 'khachhang3@gmail.com',
                'first_name': 'Mai',
                'last_name': 'Vũ',
                'phone': '0955667788',
                'address': '789 Trần Phú',
                'city': 'Đà Nẵng',
                'postal_code': '550000',
                'country': 'Vietnam',
            },
        ]

        for data in customers_data:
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
                Customer.objects.create(
                    user=user,
                    phone=data['phone'],
                    address=data['address'],
                    city=data['city'],
                    postal_code=data['postal_code'],
                    country=data['country'],
                )
                self.stdout.write('  ✓ Khách hàng: {}'.format(data['username']))
            else:
                self.stdout.write('  → Đã tồn tại: {}'.format(data['username']))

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
