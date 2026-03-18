from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
import requests


def get_book(isbn):
    """Fetch book info from book-service"""
    try:
        r = requests.get(f"{settings.BOOK_SERVICE_URL}/books/{isbn}/", timeout=5)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


class CartCreate(APIView):
    """POST /carts/ - create cart for a customer"""

    def post(self, request):
        customer_id = request.data.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        cart, created = Cart.objects.get_or_create(customer_id=customer_id)
        return Response(CartSerializer(cart).data,
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CartDetail(APIView):
    """GET /carts/<customer_id>/ - view cart"""

    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CartSerializer(cart).data)

    def delete(self, request, customer_id):
        """Clear cart (after order placed)"""
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart.items.all().delete()
            return Response({'message': 'Cart cleared'})
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)


class CartItemAdd(APIView):
    """POST /carts/<customer_id>/items/ - add a book to cart"""

    def post(self, request, customer_id):
        book_isbn = request.data.get('book_isbn')
        quantity = int(request.data.get('quantity', 1))

        if not book_isbn:
            return Response({'error': 'book_isbn is required'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate book with book-service
        book = get_book(book_isbn)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)

        if book.get('stock_quantity', 0) < quantity:
            return Response({'error': 'Not enough stock'}, status=status.HTTP_400_BAD_REQUEST)

        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            book_isbn=book_isbn,
            defaults={
                'book_title': book.get('title', ''),
                'book_price': book.get('price', 0),
                'quantity': quantity,
            }
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.book_price = book.get('price', cart_item.book_price)
            cart_item.save()

        return Response(CartItemSerializer(cart_item).data,
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CartItemDetail(APIView):
    """PUT / DELETE /carts/<customer_id>/items/<item_id>/"""

    def put(self, request, customer_id, item_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        quantity = int(request.data.get('quantity', cart_item.quantity))

        if quantity <= 0:
            cart_item.delete()
            return Response({'message': 'Item removed'})

        # Validate stock
        book = get_book(cart_item.book_isbn)
        if book and book.get('stock_quantity', 0) < quantity:
            return Response({'error': 'Not enough stock'}, status=status.HTTP_400_BAD_REQUEST)

        cart_item.quantity = quantity
        cart_item.save()
        return Response(CartItemSerializer(cart_item).data)

    def delete(self, request, customer_id, item_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
            cart_item.delete()
            return Response({'message': 'Item removed'})
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
