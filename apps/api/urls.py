"""
urls.py – REST API URL routing for OrganicMart.

Base: /api/
JWT:  POST /api/token/          → obtain access + refresh tokens
      POST /api/token/refresh/  → refresh access token
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

app_name = 'api'

urlpatterns = [
    # ── JWT Auth ──────────────────────────────────────────────────────────
    path('token/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # ── Current User ──────────────────────────────────────────────────────
    path('me/', views.MeView.as_view(), name='me'),

    # ── Categories ────────────────────────────────────────────────────────
    path('categories/', views.CategoryListView.as_view(), name='category_list'),

    # ── Products ──────────────────────────────────────────────────────────
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/<slug:slug>/reviews/', views.ReviewCreateView.as_view(), name='review_create'),

    # ── Cart ──────────────────────────────────────────────────────────────
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/items/', views.CartItemView.as_view(), name='cart_item_add'),
    path('cart/items/<int:item_id>/', views.CartItemView.as_view(), name='cart_item_delete'),

    # ── Orders ────────────────────────────────────────────────────────────
    path('orders/', views.OrderListView.as_view(), name='order_list'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order_detail'),
]
