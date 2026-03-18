"""
API Gateway Views
=================
All web-facing views.  Each view calls one or more backend micro-services
via HTTP, converts the JSON response to template-friendly objects (DotDict /
AllableList) and renders the same templates that the monolith used.
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from .utils import (
    GatewayUser, AnonymousGatewayUser,
    service_get, service_post, service_put, service_patch, service_delete,
    wrap, DotDict, AllableList,
)

CUSTOMER_SVC = settings.CUSTOMER_SERVICE_URL
BOOK_SVC = settings.BOOK_SERVICE_URL
CART_SVC = settings.CART_SERVICE_URL
ORDER_SVC = settings.ORDER_SERVICE_URL
INVENTORY_SVC = settings.INVENTORY_SERVICE_URL
REVIEW_SVC = settings.REVIEW_SERVICE_URL
PAYMENT_SVC = settings.PAYMENT_SERVICE_URL


# ─── Session helpers ──────────────────────────────────────────────────────────

def _get_gw_user(request):
    data = request.session.get('gateway_user')
    return GatewayUser(data) if data else AnonymousGatewayUser()


def _require_customer(request):
    user = _get_gw_user(request)
    if not user.is_authenticated or not user.customer_profile:
        messages.error(request, 'Please login as a customer first.')
        return None, redirect('customer_login')
    return user, None


def _require_employee(request):
    user = _get_gw_user(request)
    if not user.is_authenticated or not user.employee_profile:
        messages.error(request, 'Employee access only.')
        return None, redirect('employee_login')
    return user, None


# ─── Public / Home ────────────────────────────────────────────────────────────

def _get_book_rating(isbn):
    """Fetch average rating for a book from review-service"""
    try:
        reviews = service_get(f"{REVIEW_SVC}/reviews/", params={'book_isbn': isbn}, timeout=3) or []
        if reviews:
            total = sum(r.get('rating', 0) for r in reviews)
            return round(total / len(reviews), 1)
    except Exception:
        pass
    return 0


def home(request):
    books_data = service_get(f"{BOOK_SVC}/books/", params={'in_stock': 'true'}) or []
    cats_data = service_get(f"{BOOK_SVC}/categories/") or []

    featured_books = AllableList(wrap(b) for b in books_data[:8])
    categories = AllableList(wrap(c) for c in cats_data[:6])

    # Attach average rating from review-service
    for book in featured_books:
        book.average_rating = _get_book_rating(book.isbn)

    return render(request, 'bookstore/customer/home.html', {
        'featured_books': featured_books,
        'categories': categories,
    })


# ─── Customer Auth ────────────────────────────────────────────────────────────

def customer_register(request):
    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'email': request.POST.get('email'),
            'password': request.POST.get('password'),
            'first_name': request.POST.get('first_name', ''),
            'last_name': request.POST.get('last_name', ''),
            'phone': request.POST.get('phone', ''),
            'address': request.POST.get('address', ''),
            'city': request.POST.get('city', ''),
            'postal_code': request.POST.get('postal_code', ''),
        }

        if request.POST.get('password') != request.POST.get('password_confirm'):
            messages.error(request, 'Passwords do not match!')
            return redirect('customer_register')

        result, status_code = service_post(f"{CUSTOMER_SVC}/customers/", json=data)
        if status_code in (200, 201):
            messages.success(request, 'Registration successful! Please login.')
            return redirect('customer_login')
        else:
            error_msg = result.get('email', result.get('username', 'Registration failed.')) if result else 'Service unavailable.'
            if isinstance(error_msg, list):
                error_msg = error_msg[0]
            messages.error(request, str(error_msg))

    return render(request, 'bookstore/customer/register.html')


def customer_login(request):
    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'password': request.POST.get('password'),
        }
        result, status_code = service_post(f"{CUSTOMER_SVC}/auth/customer/login/", json=data)
        if status_code == 200 and result and result.get('authenticated'):
            request.session['gateway_user'] = result
            messages.success(request, f"Welcome back, {result['username']}!")
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials or not a customer account!')

    return render(request, 'bookstore/customer/login.html')


# ─── Employee Auth ────────────────────────────────────────────────────────────

def employee_login(request):
    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'password': request.POST.get('password'),
        }
        result, status_code = service_post(f"{CUSTOMER_SVC}/auth/employee/login/", json=data)
        if status_code == 200 and result and result.get('authenticated'):
            request.session['gateway_user'] = result
            messages.success(request, f"Welcome, {result['username']}!")
            return redirect('employee_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not an employee account!')

    return render(request, 'bookstore/employee/login.html')


def user_logout(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully!')
    return redirect('home')


# ─── Employee Dashboard ───────────────────────────────────────────────────────

def employee_dashboard(request):
    user, redir = _require_employee(request)
    if redir:
        return redir

    books_data = service_get(f"{BOOK_SVC}/books/") or []
    orders_data = service_get(f"{ORDER_SVC}/orders/") or []

    total_books = len(books_data)
    total_orders = len(orders_data)
    pending_orders = sum(1 for o in orders_data if o.get('status') == 'pending')
    low_stock_books = sum(1 for b in books_data if b.get('stock_quantity', 0) < 10)
    recent_orders = AllableList(wrap(o) for o in orders_data[:5])

    return render(request, 'bookstore/employee/dashboard.html', {
        'total_books': total_books,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'low_stock_books': low_stock_books,
        'recent_orders': recent_orders,
    })


# ─── Employee Book Management ─────────────────────────────────────────────────

def book_list(request):
    user, redir = _require_employee(request)
    if redir:
        return redir

    query = request.GET.get('q', '')
    params = {'q': query} if query else {}
    books_data = service_get(f"{BOOK_SVC}/books/", params=params) or []
    books = AllableList(wrap(b) for b in books_data)

    return render(request, 'bookstore/employee/book_list.html', {
        'books': books,
        'query': query,
    })


def book_create(request):
    user, redir = _require_employee(request)
    if redir:
        return redir

    if request.method == 'POST':
        data = {
            'isbn': request.POST.get('isbn'),
            'title': request.POST.get('title'),
            'description': request.POST.get('description', ''),
            'price': request.POST.get('price'),
            'publication_date': request.POST.get('publication_date') or None,
            'pages': request.POST.get('pages') or None,
            'stock_quantity': request.POST.get('stock_quantity', 0),
            'image_url': request.POST.get('image_url', ''),
            'publisher_id': request.POST.get('publisher') or None,
            'language_id': request.POST.get('language') or None,
            'book_format_id': request.POST.get('book_format') or None,
            'author_ids': request.POST.getlist('authors'),
            'category_ids': request.POST.getlist('categories'),
        }
        result, status_code = service_post(f"{BOOK_SVC}/books/", json=data)
        if status_code in (200, 201):
            messages.success(request, f'Book "{data["title"]}" created successfully!')
            return redirect('book_list')
        else:
            messages.error(request, f'Failed to create book: {result}')

    authors = service_get(f"{BOOK_SVC}/authors/") or []
    publishers = service_get(f"{BOOK_SVC}/publishers/") or []
    categories = service_get(f"{BOOK_SVC}/categories/") or []
    languages = service_get(f"{BOOK_SVC}/languages/") or []
    formats = service_get(f"{BOOK_SVC}/formats/") or []

    return render(request, 'bookstore/employee/book_form.html', {
        'authors': AllableList(wrap(a) for a in authors),
        'publishers': AllableList(wrap(p) for p in publishers),
        'categories': AllableList(wrap(c) for c in categories),
        'languages': AllableList(wrap(l) for l in languages),
        'formats': AllableList(wrap(f) for f in formats),
    })


def book_edit(request, isbn):
    user, redir = _require_employee(request)
    if redir:
        return redir

    if request.method == 'POST':
        data = {
            'title': request.POST.get('title'),
            'description': request.POST.get('description', ''),
            'price': request.POST.get('price'),
            'publication_date': request.POST.get('publication_date') or None,
            'pages': request.POST.get('pages') or None,
            'stock_quantity': request.POST.get('stock_quantity', 0),
            'image_url': request.POST.get('image_url', ''),
            'publisher_id': request.POST.get('publisher') or None,
            'language_id': request.POST.get('language') or None,
            'book_format_id': request.POST.get('book_format') or None,
            'author_ids': request.POST.getlist('authors'),
            'category_ids': request.POST.getlist('categories'),
        }
        result, status_code = service_put(f"{BOOK_SVC}/books/{isbn}/", json=data)
        if status_code in (200, 201):
            messages.success(request, 'Book updated successfully!')
            return redirect('book_list')
        else:
            messages.error(request, f'Failed to update book: {result}')

    book_data = service_get(f"{BOOK_SVC}/books/{isbn}/")
    if not book_data:
        messages.error(request, 'Book not found.')
        return redirect('book_list')

    authors = service_get(f"{BOOK_SVC}/authors/") or []
    publishers = service_get(f"{BOOK_SVC}/publishers/") or []
    categories = service_get(f"{BOOK_SVC}/categories/") or []
    languages = service_get(f"{BOOK_SVC}/languages/") or []
    formats = service_get(f"{BOOK_SVC}/formats/") or []

    return render(request, 'bookstore/employee/book_form.html', {
        'book': wrap(book_data),
        'authors': AllableList(wrap(a) for a in authors),
        'publishers': AllableList(wrap(p) for p in publishers),
        'categories': AllableList(wrap(c) for c in categories),
        'languages': AllableList(wrap(l) for l in languages),
        'formats': AllableList(wrap(f) for f in formats),
    })


# ─── Customer Book Views ──────────────────────────────────────────────────────

def book_search(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')

    params = {'in_stock': 'true'}
    if query:
        params['q'] = query
    if category_id:
        params['category'] = category_id
    if min_price:
        params['min_price'] = min_price
    if max_price:
        params['max_price'] = max_price

    books_data = service_get(f"{BOOK_SVC}/books/", params=params) or []
    cats_data = service_get(f"{BOOK_SVC}/categories/") or []

    books = AllableList(wrap(b) for b in books_data)
    categories = AllableList(wrap(c) for c in cats_data)

    # Attach average rating from review-service
    for book in books:
        book.average_rating = _get_book_rating(book.isbn)

    return render(request, 'bookstore/customer/book_search.html', {
        'books': books,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
    })


def book_detail(request, isbn):
    book_data = service_get(f"{BOOK_SVC}/books/{isbn}/")
    if not book_data:
        messages.error(request, 'Book not found.')
        return redirect('home')

    reviews_data = service_get(f"{REVIEW_SVC}/reviews/", params={'book_isbn': isbn}) or []
    book = wrap(book_data)

    # Compute average rating from reviews list
    if reviews_data:
        avg = sum(r.get('rating', 0) for r in reviews_data) / len(reviews_data)
    else:
        avg = 0
    book.avg_rating = round(avg, 1)

    # Recommended books (same first category)
    recommended = AllableList()
    cats = book_data.get('categories', [])
    if cats:
        cat_id = cats[0].get('id') if isinstance(cats[0], dict) else None
        if cat_id:
            rec_data = service_get(f"{BOOK_SVC}/books/",
                                   params={'category': cat_id, 'in_stock': 'true'}) or []
            recommended = AllableList(wrap(b) for b in rec_data if b.get('isbn') != isbn)[:4]

    return render(request, 'bookstore/customer/book_detail.html', {
        'book': book,
        'reviews': AllableList(wrap(r) for r in reviews_data),
        'avg_rating': avg,
        'recommended_books': recommended,
    })


# ─── Cart Views ───────────────────────────────────────────────────────────────

def _adapt_cart_data(cart_data):
    """
    Add template-compatibility aliases to cart/cart-item dicts returned by
    cart-service so that the original monolith templates work without changes.
    """
    for item in cart_data.get('items', []):
        # Template uses item.book.title, item.book.price, item.book.authors.all
        item.setdefault('book', {
            'title': item.get('book_title', ''),
            'price': item.get('book_price', 0),
            'isbn': item.get('book_isbn', ''),
            'authors': [],
            'stock_quantity': 9999,
        })
        # Template uses {{ item.get_subtotal }}
        item.setdefault('get_subtotal', item.get('subtotal', 0))

    # Template uses cart.get_total and cart.get_item_count
    cart_data.setdefault('get_total', cart_data.get('total', 0))
    cart_data.setdefault('get_item_count', cart_data.get('item_count', 0))
    return cart_data


def cart_view(request):
    user, redir = _require_customer(request)
    if redir:
        return redir

    customer_id = user._data.get('customer_id')
    cart_data = service_get(f"{CART_SVC}/carts/{customer_id}/")
    if not cart_data:
        # Auto-create cart
        service_post(f"{CART_SVC}/carts/", json={'customer_id': customer_id})
        cart_data = {'customer_id': customer_id, 'items': [], 'total': 0, 'item_count': 0}

    cart = wrap(_adapt_cart_data(cart_data))
    return render(request, 'bookstore/customer/cart.html', {'cart': cart})


@require_POST
def add_to_cart(request, isbn):
    user, redir = _require_customer(request)
    if redir:
        return JsonResponse({'success': False, 'message': 'Login required'})

    customer_id = user._data.get('customer_id')
    quantity = int(request.POST.get('quantity', 1))

    result, status_code = service_post(
        f"{CART_SVC}/carts/{customer_id}/items/",
        json={'book_isbn': isbn, 'quantity': quantity}
    )

    if status_code in (200, 201):
        cart_data = service_get(f"{CART_SVC}/carts/{customer_id}/") or {}
        messages.success(request, 'Added to cart!')
        return JsonResponse({'success': True, 'cart_count': cart_data.get('item_count', 0)})
    else:
        error = result.get('error', 'Could not add to cart') if result else 'Service unavailable'
        return JsonResponse({'success': False, 'message': error})


@require_POST
def update_cart_item(request, item_id):
    user, redir = _require_customer(request)
    if redir:
        return JsonResponse({'success': False, 'message': 'Login required'})

    customer_id = user._data.get('customer_id')
    quantity = int(request.POST.get('quantity', 1))

    result, status_code = service_put(
        f"{CART_SVC}/carts/{customer_id}/items/{item_id}/",
        json={'quantity': quantity}
    )

    if status_code == 200:
        messages.success(request, 'Cart updated!')
        return JsonResponse({'success': True})
    else:
        return JsonResponse({'success': False, 'message': 'Update failed'})


@require_POST
def remove_from_cart(request, item_id):
    user, redir = _require_customer(request)
    if redir:
        return redirect('customer_login')

    customer_id = user._data.get('customer_id')
    service_delete(f"{CART_SVC}/carts/{customer_id}/items/{item_id}/")
    messages.success(request, 'Item removed from cart!')
    return redirect('cart_view')


# ─── Checkout & Orders ────────────────────────────────────────────────────────

def checkout(request):
    user, redir = _require_customer(request)
    if redir:
        return redir

    customer_id = user._data.get('customer_id')
    cart_data = service_get(f"{CART_SVC}/carts/{customer_id}/")

    if not cart_data or not cart_data.get('items'):
        messages.error(request, 'Your cart is empty!')
        return redirect('cart_view')

    # Get customer's tier info
    tier_data = service_get(f"{CUSTOMER_SVC}/customers/{customer_id}/tier/")
    discount_percent = 0
    current_tier = None
    if tier_data:
        discount_percent = tier_data.get('discount_percent', 0)
        current_tier = tier_data.get('current_tier')

    # Calculate totals
    cart_total = cart_data.get('total', 0)
    discount_amount = round((cart_total * discount_percent) / 100, 2)
    discounted_total = round(cart_total - discount_amount, 2)

    if request.method == 'POST':
        order_data = {
            'customer_id': customer_id,
            'shipping_address': request.POST.get('address'),
            'shipping_city': request.POST.get('city'),
            'shipping_postal_code': request.POST.get('postal_code'),
            'shipping_country': request.POST.get('country', 'Vietnam'),
            'notes': request.POST.get('notes', ''),
            'payment_method': request.POST.get('payment_method', 'cash'),
            'carrier': request.POST.get('carrier', 'Vietnam Post'),
            'original_total': str(cart_total),  # Store original total
            'discount_percent': str(discount_percent),  # Store discount percent used
            'discount_amount': str(discount_amount),  # Store discount amount
        }
        result, status_code = service_post(f"{ORDER_SVC}/orders/", json=order_data)
        if status_code in (200, 201) and result:
            order_id = result.get('id')
            messages.success(request, f'Order #{order_id} placed successfully!')
            return redirect('order_confirmation', order_id=order_id)
        else:
            messages.error(request, f'Checkout failed: {result}')

    cart = wrap(_adapt_cart_data(cart_data))
    customer_data = service_get(f"{CUSTOMER_SVC}/customers/{customer_id}/") or {}
    customer = wrap(customer_data) if customer_data else None

    return render(request, 'bookstore/customer/checkout.html', {
        'cart': cart,
        'customer': customer,
        'discount_percent': discount_percent,
        'discount_amount': discount_amount,
        'discounted_total': discounted_total,
        'current_tier': current_tier,
    })


def order_confirmation(request, order_id):
    user, redir = _require_customer(request)
    if redir:
        return redir

    order_data = service_get(f"{ORDER_SVC}/orders/{order_id}/")
    if not order_data:
        messages.error(request, 'Order not found.')
        return redirect('home')

    return render(request, 'bookstore/customer/order_confirmation.html', {
        'order': wrap(order_data),
    })


def order_history(request):
    user, redir = _require_customer(request)
    if redir:
        return redir

    customer_id = user._data.get('customer_id')
    orders_data = service_get(f"{ORDER_SVC}/orders/", params={'customer_id': customer_id}) or []

    # Sync total_spent from delivered orders (fixes missed updates when shipment → delivered)
    sync_result, sync_code = service_post(
        f"{CUSTOMER_SVC}/customers/{customer_id}/sync-total/", json={}, timeout=10
    )
    if sync_code == 200 and sync_result:
        current_tier = sync_result.get('current_tier')
        total_spent = sync_result.get('total_spent', 0)
        discount_percent = (current_tier.get('discount_percent', 0) if current_tier else 0)
    else:
        tier_data = service_get(f"{CUSTOMER_SVC}/customers/{customer_id}/tier/") or {}
        current_tier = tier_data.get('current_tier')
        total_spent = tier_data.get('total_spent', 0)
        discount_percent = tier_data.get('discount_percent', 0)

    return render(request, 'bookstore/customer/order_history.html', {
        'orders': AllableList(wrap(o) for o in orders_data),
        'current_tier': current_tier,
        'total_spent': total_spent,
        'discount_percent': discount_percent,
    })


# ─── Reviews ─────────────────────────────────────────────────────────────────

@require_POST
def add_review(request, isbn):
    user, redir = _require_customer(request)
    if redir:
        return JsonResponse({'success': False, 'message': 'Login required'})

    customer_id = user._data.get('customer_id')
    data = {
        'customer_id': customer_id,
        'rating': request.POST.get('rating'),
        'comment': request.POST.get('comment', ''),
    }
    service_post(f"{REVIEW_SVC}/reviews/", json={**data, 'book_isbn': isbn})
    messages.success(request, 'Review submitted successfully!')
    return redirect('book_detail', isbn=isbn)


# ─── Employee Order Management ────────────────────────────────────────────────

def employee_order_list(request):
    user, redir = _require_employee(request)
    if redir:
        return redir

    status_filter = request.GET.get('status', '')
    params = {}
    if status_filter:
        params['status'] = status_filter
    orders_data = service_get(f"{ORDER_SVC}/orders/", params=params) or []

    return render(request, 'bookstore/employee/order_list.html', {
        'orders': AllableList(wrap(o) for o in orders_data),
        'status_filter': status_filter,
    })


def employee_order_detail(request, order_id):
    user, redir = _require_employee(request)
    if redir:
        return redir

    order_data = service_get(f"{ORDER_SVC}/orders/{order_id}/")
    if not order_data:
        messages.error(request, 'Order not found.')
        return redirect('employee_order_list')

    # Enrich order with customer details from customer-service
    customer_id = order_data.get('customer_id')
    customer_data = service_get(f"{CUSTOMER_SVC}/customers/{customer_id}/") if customer_id else None
    if customer_data:
        order_data['customer'] = customer_data
    else:
        order_data['customer'] = {
            'id': customer_id,
            'phone': 'N/A',
            'user': {'username': f'customer_{customer_id}', 'email': '', 'first_name': '', 'last_name': ''},
        }

    # Add get_full_name to the nested user dict
    customer_user = order_data['customer'].get('user', {})
    customer_user.setdefault('get_full_name', f"{customer_user.get('first_name', '')} {customer_user.get('last_name', '')}".strip())

    return render(request, 'bookstore/employee/order_detail.html', {
        'order': wrap(order_data),
    })


def create_shipment(request, order_id):
    user, redir = _require_employee(request)
    if redir:
        return redir

    if request.method == 'POST':
        data = {
            'order_id': order_id,
            'carrier': request.POST.get('carrier', 'Vietnam Post'),
        }
        result, status_code = service_post(f"{ORDER_SVC}/shipments/", json=data)
        if status_code in (200, 201):
            messages.success(request, 'Shipment created successfully!')
            return redirect('employee_order_detail', order_id=order_id)
        else:
            messages.error(request, f'Failed to create shipment: {result}')

    order_data = service_get(f"{ORDER_SVC}/orders/{order_id}/")
    return render(request, 'bookstore/employee/create_shipment.html', {
        'order': wrap(order_data) if order_data else None,
    })


def update_shipment_status(request, shipment_id):
    user, redir = _require_employee(request)
    if redir:
        return redir

    # GET: Show the update form
    if request.method == 'GET':
        shipment_data = service_get(f"{ORDER_SVC}/shipments/{shipment_id}/")
        if not shipment_data:
            messages.error(request, 'Shipment not found or order-service unavailable.')
            return redirect('employee_order_list')

        return render(request, 'bookstore/employee/update_shipment.html', {
            'shipment': wrap(shipment_data),
        })

    # POST: Update the shipment status
    if request.method == 'POST':
        new_status = request.POST.get('status')

        # Get current shipment to know the order_id before updating
        shipment_before = service_get(f"{ORDER_SVC}/shipments/{shipment_id}/")
        order_id = shipment_before.get('order_id') if shipment_before else None

        result, status_code = service_patch(
            f"{ORDER_SVC}/shipments/{shipment_id}/status/",
            json={'status': new_status}
        )
        if status_code == 200 and result:
            if not order_id:
                order_id = result.get('order_id')
            messages.success(request, f'Shipment status updated to: {new_status}')
            return redirect('employee_order_detail', order_id=order_id) if order_id else redirect('employee_order_list')
        else:
            messages.error(request, 'Failed to update shipment status.')
            return redirect('employee_order_list')

    return redirect('employee_order_list')
