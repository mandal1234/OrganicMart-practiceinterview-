from django.urls import path
from . import views

# App namespace to avoid URL conflicts / URL conflicts se bachne ke liye namespace
app_name = 'products'

urlpatterns = [
    # Customer URLs / Customers ke liye URLs
    # List all products / Saare products dikhane ka URL
    path('', views.product_list, name='product_list'),
    # Product details by slug / Ek product ki details dekhne ka URL
    path('<slug:slug>/', views.product_detail, name='product_detail'),
    # Submit review for a product / Review submit karne ka URL
    path('<int:product_id>/review/', views.submit_review, name='submit_review'),

    # Seller URLs / Sellers ke liye URLs
    # Dashboard to see their products / Seller dashboard ka URL
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    # Add new product / Naya product add karne ka URL
    path('seller/product/add/', views.seller_add_product, name='seller_add_product'),
    # Edit existing product / Product edit karne ka URL
    path('seller/product/<int:product_id>/edit/', views.seller_edit_product, name='seller_edit_product'),
]
