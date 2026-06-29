"""
views.py – Custom Admin Dashboard for OrganicMart.

Features:
- Dashboard with key statistics (revenue, orders, customers)
- Order management with status update
- Payment management with search
- Customer list
- Reports: daily sales, monthly sales, GST report (CSV export)
- Invoice generation (HTML print)
- Tracking number update
- Email notifications on status change

All views are protected by @staff_required decorator.
"""
import csv
import io
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.db.models.functions import TruncMonth, TruncDate
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.orders.models import Order, OrderItem, Payment
from apps.products.models import Product
from apps.orders.emails import send_shipping_email, send_delivery_email


def admin_required(view_func):
    """Decorator: ensures user is staff/superuser."""
    return login_required(staff_member_required(view_func))


# ── Dashboard ─────────────────────────────────────────────────────────────────

@admin_required
def dashboard(request):
    """Admin dashboard with key KPIs and recent data."""
    today = timezone.now().date()
    month_start = today.replace(day=1)

    # Order counts
    total_orders    = Order.objects.count()
    today_orders    = Order.objects.filter(created_at__date=today).count()
    pending_orders  = Order.objects.filter(status=Order.Status.PENDING).count()
    delivered_orders = Order.objects.filter(status=Order.Status.DELIVERED).count()

    # Revenue
    total_revenue   = Order.objects.filter(is_paid=True).aggregate(t=Sum('total_amount'))['t'] or Decimal('0')
    monthly_revenue = Order.objects.filter(is_paid=True, created_at__date__gte=month_start).aggregate(t=Sum('total_amount'))['t'] or Decimal('0')
    cod_pending_revenue = Order.objects.filter(payment_method='COD', is_paid=False).aggregate(t=Sum('total_amount'))['t'] or Decimal('0')

    # Customers
    total_customers = User.objects.filter(role='CUSTOMER').count()
    new_customers   = User.objects.filter(role='CUSTOMER', date_joined__date__gte=today - timedelta(days=30)).count()

    # Recent orders (last 10)
    recent_orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')[:10]

    # Monthly chart data (last 6 months)
    six_months_ago = today - timedelta(days=180)
    monthly_data = (
        Order.objects.filter(is_paid=True, created_at__date__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(revenue=Sum('total_amount'), count=Count('id'))
        .order_by('month')
    )

    # Low stock products
    low_stock = Product.objects.filter(is_active=True, stock__lte=10).order_by('stock')[:5]

    context = {
        'total_orders': total_orders,
        'today_orders': today_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'cod_pending_revenue': cod_pending_revenue,
        'total_customers': total_customers,
        'new_customers': new_customers,
        'recent_orders': recent_orders,
        'monthly_data': list(monthly_data),
        'low_stock': low_stock,
    }
    return render(request, 'dashboard/dashboard.html', context)


# ── Order Management ──────────────────────────────────────────────────────────

@admin_required
def order_management(request):
    """List and filter all orders."""
    orders = Order.objects.select_related('user', 'payment').prefetch_related('items__product')

    # Filters
    status   = request.GET.get('status')
    payment  = request.GET.get('payment')
    search   = request.GET.get('q')
    date_from = request.GET.get('date_from')
    date_to   = request.GET.get('date_to')

    if status:   orders = orders.filter(status=status)
    if payment:  orders = orders.filter(payment_method=payment)
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(full_name__icontains=search) |
            Q(mobile__icontains=search) |
            Q(email__icontains=search)
        )
    if date_from: orders = orders.filter(created_at__date__gte=date_from)
    if date_to:   orders = orders.filter(created_at__date__lte=date_to)

    orders = orders.order_by('-created_at')

    context = {
        'orders': orders,
        'status_choices': Order.Status.choices,
        'payment_choices': Order.PaymentMethod.choices,
        'current_status': status,
        'current_payment': payment,
        'search': search,
    }
    return render(request, 'dashboard/order_management.html', context)


@admin_required
def order_detail_admin(request, order_number):
    """Admin: view full order detail."""
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'dashboard/order_detail.html', {'order': order})


@admin_required
@require_POST
def update_order_status(request, order_number):
    """AJAX/POST: update order status and optionally send notification email."""
    order = get_object_or_404(Order, order_number=order_number)
    new_status      = request.POST.get('status')
    tracking_number = request.POST.get('tracking_number', '').strip()

    if new_status in dict(Order.Status.choices):
        order.status = new_status
        if tracking_number:
            order.tracking_number = tracking_number
        order.save(update_fields=['status', 'tracking_number'])

        # Send notification emails based on new status
        try:
            if new_status == Order.Status.SHIPPED:
                send_shipping_email(order)
            elif new_status == Order.Status.DELIVERED:
                send_delivery_email(order)
        except Exception:
            pass

        messages.success(request, f'Order #{order.order_number} status updated to {order.get_status_display()}.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'status': order.get_status_display()})
    return redirect('dashboard:order_management')


# ── Payment Management ────────────────────────────────────────────────────────

@admin_required
def payment_management(request):
    """Admin: list and search all payments."""
    payments = Payment.objects.select_related('order', 'order__user').order_by('-created_at')

    search = request.GET.get('q')
    status = request.GET.get('status')
    gateway = request.GET.get('gateway')

    if search:
        payments = payments.filter(
            Q(transaction_id__icontains=search) |
            Q(order__order_number__icontains=search) |
            Q(order__full_name__icontains=search) |
            Q(order__mobile__icontains=search)
        )
    if status:  payments = payments.filter(status=status)
    if gateway: payments = payments.filter(gateway=gateway)

    context = {
        'payments': payments,
        'status_choices': Payment.Status.choices,
        'gateway_choices': Payment.Gateway.choices,
        'search': search,
        'current_status': status,
        'current_gateway': gateway,
    }
    return render(request, 'dashboard/payment_management.html', context)


# ── Customer Management ───────────────────────────────────────────────────────

@admin_required
def customer_list(request):
    """Admin: list all customers with order counts."""
    search = request.GET.get('search')
    customers = User.objects.filter(role='CUSTOMER').annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total_amount'),
    )
    if search:
        customers = customers.filter(
            Q(email__icontains=search) |
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(phone_number__icontains=search)
        )
    customers = customers.order_by('-date_joined')
    return render(request, 'dashboard/customer_list.html', {'customers': customers, 'search': search})


# ── Invoice / Packing Slip ────────────────────────────────────────────────────

@admin_required
def generate_invoice(request, order_number):
    """Generate a printable invoice HTML page."""
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'dashboard/invoice.html', {'order': order})


@admin_required
def generate_packing_slip(request, order_number):
    """Generate a printable packing slip."""
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'dashboard/packing_slip.html', {'order': order})


# ── Reports & CSV Exports ─────────────────────────────────────────────────────

@admin_required
def reports(request):
    """Reports overview page."""
    return render(request, 'dashboard/reports.html')


@admin_required
def export_daily_sales(request):
    """Export daily sales as CSV for a date range."""
    date_from = request.GET.get('date_from', str(date.today() - timedelta(days=30)))
    date_to   = request.GET.get('date_to', str(date.today()))

    orders = (
        Order.objects
        .filter(created_at__date__gte=date_from, created_at__date__lte=date_to)
        .annotate(order_date=TruncDate('created_at'))
        .values('order_date')
        .annotate(
            num_orders=Count('id'),
            total_revenue=Sum('total_amount'),
            total_gst=Sum('gst_amount'),
        )
        .order_by('order_date')
    )

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="daily_sales_{date_from}_to_{date_to}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'No. of Orders', 'Total Revenue (Rs.)', 'GST (Rs.)'])
    for row in orders:
        writer.writerow([
            row['order_date'],
            row['num_orders'],
            row['total_revenue'] or 0,
            row['total_gst'] or 0,
        ])
    return response


@admin_required
def export_order_report(request):
    """Export all orders as CSV."""
    orders = Order.objects.select_related('user', 'payment').order_by('-created_at')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="orders_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Order Number', 'Date', 'Customer Name', 'Email', 'Mobile',
        'City', 'State', 'Payment Method', 'Order Status', 'Is Paid',
        'Subtotal', 'Shipping', 'GST', 'Discount', 'Grand Total',
        'Transaction ID',
    ])

    for order in orders:
        txn = getattr(order, 'payment', None)
        writer.writerow([
            order.order_number,
            order.created_at.strftime('%Y-%m-%d %H:%M'),
            order.full_name,
            order.email,
            order.mobile,
            order.city,
            order.state,
            order.get_payment_method_display(),
            order.get_status_display(),
            'Yes' if order.is_paid else 'No',
            order.subtotal,
            order.shipping_charge,
            order.gst_amount,
            order.discount_amount,
            order.total_amount,
            txn.transaction_id if txn else '',
        ])
    return response


@admin_required
def export_gst_report(request):
    """Export GST report as CSV."""
    date_from = request.GET.get('date_from', str(date.today().replace(day=1)))
    date_to   = request.GET.get('date_to', str(date.today()))

    orders = Order.objects.filter(created_at__date__gte=date_from, created_at__date__lte=date_to)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="gst_report_{date_from}_to_{date_to}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Order Number', 'Date', 'Customer', 'Subtotal', 'GST (5%)', 'Grand Total', 'Payment Status'
    ])
    for order in orders:
        writer.writerow([
            order.order_number,
            order.created_at.strftime('%Y-%m-%d'),
            order.full_name,
            order.subtotal,
            order.gst_amount,
            order.total_amount,
            'Paid' if order.is_paid else 'Pending',
        ])
    return response


@admin_required
def export_payment_report(request):
    """Export all payment records as CSV."""
    payments = Payment.objects.select_related('order').order_by('-created_at')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="payment_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Payment ID', 'Order Number', 'Customer', 'Gateway', 'Method',
        'Amount', 'Status', 'Transaction ID', 'Date',
    ])
    for p in payments:
        writer.writerow([
            p.id,
            p.order.order_number,
            p.order.full_name,
            p.get_gateway_display(),
            p.payment_method,
            p.amount,
            p.get_status_display(),
            p.transaction_id,
            p.created_at.strftime('%Y-%m-%d %H:%M'),
        ])
    return response
