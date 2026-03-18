from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),

    # Customer Authentication
    path('register/', views.customer_register, name='customer_register'),
    path('login/', views.customer_login, name='customer_login'),
    path('logout/', views.user_logout, name='logout'),

    # Employee Authentication
    path('employee/login/', views.employee_login, name='employee_login'),
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),

    # Employee Book Management
    path('employee/books/', views.book_list, name='book_list'),
    path('employee/books/add/', views.book_create, name='book_create'),
    path('employee/books/<str:isbn>/edit/', views.book_edit, name='book_edit'),

    # Employee Order & Shipment Management
    path('employee/orders/', views.employee_order_list, name='employee_order_list'),
    path('employee/orders/<int:order_id>/', views.employee_order_detail, name='employee_order_detail'),
    path('employee/shipments/create/<int:order_id>/', views.create_shipment, name='create_shipment'),
    path('employee/shipments/<int:shipment_id>/update/', views.update_shipment_status, name='update_shipment_status'),

    # Customer Book Browsing
    path('search/', views.book_search, name='book_search'),
    path('book/<str:isbn>/', views.book_detail, name='book_detail'),

    # Shopping Cart
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<str:isbn>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Checkout & Orders
    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:order_id>/confirmation/', views.order_confirmation, name='order_confirmation'),
    path('orders/', views.order_history, name='order_history'),

    # Reviews
    path('book/<str:isbn>/review/', views.add_review, name='add_review'),
]
