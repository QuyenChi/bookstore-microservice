from django.urls import path
from .views import CartCreate, CartDetail, CartItemAdd, CartItemDetail

urlpatterns = [
    path('carts/', CartCreate.as_view(), name='cart-create'),
    path('carts/<int:customer_id>/', CartDetail.as_view(), name='cart-detail'),
    path('carts/<int:customer_id>/items/', CartItemAdd.as_view(), name='cart-item-add'),
    path('carts/<int:customer_id>/items/<int:item_id>/', CartItemDetail.as_view(), name='cart-item-detail'),
]
