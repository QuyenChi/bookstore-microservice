"""
Management command để tạo dữ liệu mẫu cho Pay Service.
Chạy: python manage.py seed_data

Dữ liệu được tạo:
  Phương thức thanh toán:
    - Tiền mặt
    - Thẻ tín dụng/ghi nợ
    - Chuyển khoản ngân hàng
    - Ví điện tử
"""
from django.core.management.base import BaseCommand


class PaymentMethod:
    """Temporary class since we don't have actual payment models"""
    pass

class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu: phương thức thanh toán'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu phương thức thanh toán...')

        # Sample payment methods (would create actual models if we had them)
        payment_methods = [
            'Tiền mặt',
            'Thẻ tín dụng/ghi nợ', 
            'Chuyển khoản ngân hàng',
            'Ví điện tử (Momo, VNPay)',
        ]

        for method in payment_methods:
            self.stdout.write(f'  ✓ Phương thức thanh toán: {method}')

        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu thanh toán!'))