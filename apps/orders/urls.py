"""
urls.py
This file maps URLs to views in the orders app.
यह फ़ाइल ऑर्डर्स ऐप में URL को व्यूज़ (views) के साथ मैप करती है।
"""

from django.urls import path
from django.shortcuts import redirect
from . import views

app_name = 'orders'

urlpatterns = [
    # Checkout process (चेकआउट प्रक्रिया)
    path('checkout/', views.checkout, name='checkout'),
    
    # Payment verification (भुगतान सत्यापन)
    path('payment/verify/', views.razorpay_verify, name='razorpay_verify'),
    
    # Success and failure pages (सफलता और विफलता पृष्ठ)
    path('success/<str:order_number>/', views.order_success, name='order_success'),
    path('failed/<str:order_number>/', views.order_failed, name='order_failed'),
    
    # User's order history (उपयोगकर्ता का ऑर्डर इतिहास)
    path('my-orders/', views.order_list, name='order_list'),
    path('my-orders/<str:order_number>/', views.order_detail, name='order_detail'),
    
    # Legacy redirect for old success URL (पुराने सफलता URL के लिए लेगेसी रीडायरेक्ट)
    path('success/', lambda request: redirect('/'), name='payment_success'),
]
