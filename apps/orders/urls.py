from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/',                          views.checkout,        name='checkout'),
    path('payment/verify/',                    views.razorpay_verify, name='razorpay_verify'),
    path('success/<str:order_number>/',        views.order_success,   name='order_success'),
    path('failed/<str:order_number>/',         views.order_failed,    name='order_failed'),
    path('my-orders/',                         views.order_list,      name='order_list'),
    path('my-orders/<str:order_number>/',      views.order_detail,    name='order_detail'),
    # Legacy redirect
    path('success/', lambda r: __import__('django.shortcuts', fromlist=['redirect']).redirect('/'), name='payment_success'),
]
