from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from django.utils import timezone
from .models import Order, OrderItem, Shipment
from .serializers import OrderSerializer, CreateOrderSerializer, ShipmentSerializer
import requests
import uuid
from datetime import timedelta
from decimal import Decimal


def get_cart(customer_id):
    try:
        r = requests.get(f"{settings.CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


def clear_cart(customer_id):
    try:
        requests.delete(f"{settings.CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
    except requests.RequestException:
        pass


def update_book_stock(isbn, delta):
    try:
        requests.patch(
            f"{settings.BOOK_SERVICE_URL}/books/{isbn}/stock/",
            json={'delta': delta},
            timeout=5
        )
    except requests.RequestException:
        pass


def create_payment(order_id, payment_method, amount):
    try:
        requests.post(
            f"{settings.PAYMENT_SERVICE_URL}/payments/",
            json={
                'order_id': order_id,
                'payment_method': payment_method,
                'amount': str(amount),
                'status': 'pending',
            },
            timeout=5
        )
    except requests.RequestException:
        pass


# ─── Orders ───────────────────────────────────────────────────────────────────

class OrderListCreate(APIView):
    """GET /orders/?customer_id=X  |  POST /orders/ (create from cart)"""

    def get(self, request):
        customer_id = request.GET.get('customer_id')
        status_filter = request.GET.get('status')
        # Optional: return only delivered total for a customer (for tier sync)
        delivered_total_only = request.GET.get('delivered_total_only') == '1'

        if delivered_total_only and customer_id:
            from django.db.models import Sum
            cid = int(customer_id)
            total = Order.objects.filter(
                customer_id=cid,
                status='delivered'
            ).aggregate(s=Sum('total_amount'))['s'] or 0
            return Response({'customer_id': cid, 'delivered_total': float(total)})

        orders = Order.objects.all()
        if customer_id:
            orders = orders.filter(customer_id=customer_id)
        if status_filter:
            orders = orders.filter(status=status_filter)
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer_id = data['customer_id']

        # Fetch cart from cart-service
        cart = get_cart(customer_id)
        if not cart or not cart.get('items'):
            return Response({'error': 'Cart is empty or not found'}, status=status.HTTP_400_BAD_REQUEST)

        items = cart['items']
        total = sum(Decimal(str(item['book_price'])) * item['quantity'] for item in items)

        # Create order
        original_total = data.get('original_total', total)
        discount_percent = data.get('discount_percent', 0)
        discount_amount = data.get('discount_amount', 0)
        
        order = Order.objects.create(
            customer_id=customer_id,
            total_amount=total,  # This is the discounted total
            original_total=original_total,
            discount_percent=discount_percent,
            discount_amount=discount_amount,
            shipping_address=data['shipping_address'],
            shipping_city=data['shipping_city'],
            shipping_postal_code=data['shipping_postal_code'],
            shipping_country=data.get('shipping_country', 'Vietnam'),
            notes=data.get('notes', ''),
        )

        # Create order items & update stock
        for item in items:
            OrderItem.objects.create(
                order=order,
                book_isbn=item['book_isbn'],
                book_title=item.get('book_title', ''),
                quantity=item['quantity'],
                price=item['book_price'],
            )
            update_book_stock(item['book_isbn'], -item['quantity'])

        # Notify payment-service to create a pending payment
        create_payment(order.id, data.get('payment_method', 'cash'), total)

        # Clear cart
        clear_cart(customer_id)

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetail(APIView):
    """GET / PATCH /orders/<id>/"""

    def get(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OrderSerializer(order).data)

    def patch(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status:
            order.status = new_status
            order.save()
        return Response(OrderSerializer(order).data)


# ─── Shipments ────────────────────────────────────────────────────────────────

class ShipmentCreate(APIView):
    """POST /shipments/ - create or update shipment for an order"""

    def post(self, request):
        order_id = request.data.get('order_id')
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        if hasattr(order, 'shipment'):
            return Response({'error': 'Shipment already exists'}, status=status.HTTP_400_BAD_REQUEST)

        tracking_number = str(uuid.uuid4())[:16].upper()
        carrier = request.data.get('carrier', 'Vietnam Post')

        shipment = Shipment.objects.create(
            order=order,
            tracking_number=tracking_number,
            carrier=carrier,
            status='preparing',
            estimated_delivery=(timezone.now() + timedelta(days=5)).date(),
        )

        order.status = 'processing'
        order.save()

        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentUpdate(APIView):
    """PATCH /shipments/<id>/status/"""

    def patch(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status:
            shipment.status = new_status

            if new_status == 'shipped' and not shipment.shipped_date:
                shipment.shipped_date = timezone.now()
                shipment.order.status = 'shipped'
                shipment.order.save()

            if new_status == 'delivered' and not shipment.delivery_date:
                shipment.delivery_date = timezone.now()
                shipment.order.status = 'delivered'
                shipment.order.save()

                # Update customer's total spent and check for tier upgrade
                self._update_customer_tier(shipment.order)

            shipment.save()

        return Response(ShipmentSerializer(shipment).data)

    def _update_customer_tier(self, order):
        """Call customer-service to update customer's total spent and tier"""
        try:
            customer_service_url = getattr(settings, 'CUSTOMER_SERVICE_URL', 'http://customer-service:8000')
            customer_id = int(order.customer_id)  # Ensure integer for URL
            order_total = float(order.total_amount)

            url = f"{customer_service_url}/customers/{customer_id}/update-total/"
            payload = {'amount': order_total}

            response = requests.post(url, json=payload, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if data.get('tier_upgraded'):
                    print(f"[Order-Service] Customer {customer_id} upgraded to tier: {data.get('current_tier', {}).get('tier_name')}")
                else:
                    print(f"[Order-Service] Customer {customer_id} total_spent updated to {data.get('total_spent')}")
            else:
                print(f"[Order-Service] Failed to update customer tier: status={response.status_code}, body={response.text[:500]}")
        except requests.RequestException as e:
            print(f"[Order-Service] Request error updating customer tier: {e}")
        except Exception as e:
            print(f"[Order-Service] Error updating customer tier: {e}")


class ShipmentDetail(APIView):
    """GET /shipments/<id>/ - get shipment details"""

    def get(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)

        return Response(ShipmentSerializer(shipment).data)
