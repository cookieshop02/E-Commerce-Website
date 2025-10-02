from django.urls import path
from . import views

urlpatterns = [
    # Home & Auth
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    # Products
    path('buy/', views.buy, name='buy'),
    path('rent/', views.rent, name='rent'),
    path('upload/', views.upload, name='upload'),
    path('profile/', views.profile, name='profile'),

    # Product Actions
    path('product/<int:product_id>/delete/', views.delete_product, name='delete_product'),
    path('product/<int:product_id>/save/', views.save_product, name='save_product'),
    path('product/<int:product_id>/unsave/', views.unsave_product, name='unsave_product'),

    # 🛒 Cart
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # 💳 Checkout
    path('checkout/', views.checkout, name='checkout'),

    #my orders-----------------
    path('my-orders/', views.my_orders, name='my_orders'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('buy-product/<int:pk>/', views.buy_product_detail, name='buy_product_detail'),
    path('rent-product/<int:pk>/', views.rent_product_detail, name='rent_product_detail'),


]
