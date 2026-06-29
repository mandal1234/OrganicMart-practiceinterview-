from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Customer views
    path('', views.product_list, name='product_list'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
    path('<int:product_id>/review/', views.submit_review, name='submit_review'),

    # Seller views
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/product/add/', views.seller_add_product, name='seller_add_product'),
    path('seller/product/<int:product_id>/edit/', views.seller_edit_product, name='seller_edit_product'),
]
