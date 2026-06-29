"""
dashboard_urls.py – URL configuration for the custom Admin Dashboard.

All URLs are prefixed with /dashboard/ in the main config.
All views require staff/superuser access.
"""
from django.urls import path
from apps.orders import dashboard_views as views

app_name = 'dashboard'

urlpatterns = [
    # ── Dashboard Home ────────────────────────────────────────────────────────
    path('',                                    views.dashboard,            name='dashboard'),

    # ── Order Management ──────────────────────────────────────────────────────
    path('orders/',                             views.order_management,     name='order_management'),
    path('orders/<str:order_number>/',          views.order_detail_admin,   name='order_detail_admin'),
    path('orders/<str:order_number>/status/',   views.update_order_status,  name='update_order_status'),

    # ── Payment Management ────────────────────────────────────────────────────
    path('payments/',                           views.payment_management,   name='payment_management'),

    # ── Customer Management ───────────────────────────────────────────────────
    path('customers/',                          views.customer_list,        name='customer_list'),

    # ── Shipping / Documents ──────────────────────────────────────────────────
    path('invoice/<str:order_number>/',         views.generate_invoice,     name='generate_invoice'),
    path('packing-slip/<str:order_number>/',    views.generate_packing_slip, name='generate_packing_slip'),

    # ── Reports ───────────────────────────────────────────────────────────────
    path('reports/',                            views.reports,              name='reports'),
    path('reports/daily-sales/',                views.export_daily_sales,   name='export_daily_sales'),
    path('reports/order-report/',               views.export_order_report,  name='export_order_report'),
    path('reports/gst-report/',                 views.export_gst_report,    name='export_gst_report'),
    path('reports/payment-report/',             views.export_payment_report, name='export_payment_report'),
]
