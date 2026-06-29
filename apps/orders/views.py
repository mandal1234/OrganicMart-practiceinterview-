"""
views.py – Checkout, Payment, and Order Management views for OrganicMart.

Flow:
  1. GET  /checkout/  → Show checkout form (address + payment method)
  2. POST /checkout/  → Create order → COD success OR Razorpay modal
  3. POST /payment/verify/ → Verify Razorpay signature → success/fail
  4. GET  /success/<order_number>/ → Order success page
  5. GET  /failed/<order_number>/  → Order failed page
  6. GET  /orders/  → User order history
  7. GET  /orders/<order_number>/ → Order detail
"""
import uuid
import hmac
import hashlib
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Coupon, Order, OrderItem, Payment
from apps.carts.models import Cart, CartItem
from apps.accounts.models import Address
from .emails import send_order_confirmation_email, send_payment_success_email

# ── Constants ─────────────────────────────────────────────────────────────────
GST_RATE = Decimal('0.05')
FREE_SHIPPING_THRESHOLD = Decimal('500')
SHIPPING_CHARGE = Decimal('60')

INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka',
    'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram',
    'Nagaland', 'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu',
    'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
    'Delhi', 'Jammu & Kashmir', 'Ladakh', 'Puducherry', 'Chandigarh',
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_user_cart(request):
    """Return the authenticated user's cart or None."""
    return Cart.objects.filter(user=request.user).first()


def _compute_totals(subtotal, coupon=None):
    """Return a dict with all financial breakdown values."""
    shipping = Decimal('0') if subtotal >= FREE_SHIPPING_THRESHOLD else SHIPPING_CHARGE
    gst = (subtotal * GST_RATE).quantize(Decimal('0.01'))
    discount = Decimal('0')
    if coupon and coupon.is_valid(subtotal):
        discount = coupon.calculate_discount(subtotal).quantize(Decimal('0.01'))
    grand_total = subtotal + shipping + gst - discount
    return {
        'subtotal': subtotal,
        'shipping': shipping,
        'gst': gst,
        'discount': discount,
        'grand_total': grand_total,
    }


# ── Checkout ──────────────────────────────────────────────────────────────────

@login_required
def checkout(request):
    """Display checkout form (GET) or create an order (POST)."""
    cart = _get_user_cart(request)
    if not cart or not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('carts:cart_detail')

    # Apply coupon from session
    coupon = None
    coupon_code = request.session.get('coupon_code')
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            request.session.pop('coupon_code', None)

    subtotal = cart.get_total()
    totals = _compute_totals(subtotal, coupon)

    if request.method == 'POST':
        # ── Validate & collect form data ──────────────────────────────────────
        full_name    = request.POST.get('full_name', '').strip()
        mobile       = request.POST.get('mobile', '').strip()
        email        = request.POST.get('email', request.user.email).strip()
        address_line = request.POST.get('address_line', '').strip()
        city         = request.POST.get('city', '').strip()
        state        = request.POST.get('state', '').strip()
        pincode      = request.POST.get('pincode', '').strip()
        order_notes  = request.POST.get('order_notes', '').strip()
        payment_method = request.POST.get('payment_method', 'RAZORPAY')

        if not all([full_name, mobile, address_line, city, state, pincode]):
            messages.error(request, 'Please fill in all required address fields.')
            return render(request, 'orders/checkout.html', {
                'cart': cart, 'totals': totals, 'coupon': coupon,
                'indian_states': INDIAN_STATES,
                'form_data': request.POST,
                **totals,
            })

        # ── Create Order ──────────────────────────────────────────────────────
        order = Order.objects.create(
            user=request.user,
            order_number=Order.generate_order_number(),
            full_name=full_name,
            mobile=mobile,
            email=email,
            address_line=address_line,
            city=city,
            state=state,
            pincode=pincode,
            order_notes=order_notes,
            payment_method=payment_method,
            subtotal=totals['subtotal'],
            shipping_charge=totals['shipping'],
            gst_amount=totals['gst'],
            discount_amount=totals['discount'],
            total_amount=totals['grand_total'],
            coupon=coupon,
            coupon_code=coupon.code if coupon else '',
        )

        # Save order items
        for item in cart.items.select_related('product').all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.get_price,
            )
            # Reduce stock
            item.product.stock = max(0, item.product.stock - item.quantity)
            item.product.save(update_fields=['stock'])

        # ── Cash On Delivery ──────────────────────────────────────────────────
        if payment_method == 'COD':
            Payment.objects.create(
                order=order,
                transaction_id=f'COD-{order.order_number}',
                gateway=Payment.Gateway.COD,
                amount=order.total_amount,
                status=Payment.Status.PENDING,
                payment_method='cod',
            )
            order.status = Order.Status.CONFIRMED
            order.save(update_fields=['status'])
            cart.items.all().delete()
            request.session.pop('coupon_code', None)
            # Send confirmation email (non-blocking)
            try:
                send_order_confirmation_email(order)
            except Exception:
                pass
            return redirect('orders:order_success', order_number=order.order_number)

        # ── Razorpay (Mock if keys not configured) ────────────────────────────
        razorpay_key = getattr(settings, 'RAZORPAY_KEY_ID', '')
        if not razorpay_key or razorpay_key == 'your-razorpay-key-id':
            # Development mock — auto-succeed
            Payment.objects.create(
                order=order,
                transaction_id=f'MOCK-{uuid.uuid4().hex[:10].upper()}',
                gateway=Payment.Gateway.MOCK,
                amount=order.total_amount,
                status=Payment.Status.SUCCESS,
                payment_method='mock',
            )
            order.is_paid = True
            order.status = Order.Status.CONFIRMED
            order.save(update_fields=['is_paid', 'status'])
            cart.items.all().delete()
            request.session.pop('coupon_code', None)
            try:
                send_order_confirmation_email(order)
                send_payment_success_email(order)
            except Exception:
                pass
            return redirect('orders:order_success', order_number=order.order_number)

        # ── Live Razorpay ─────────────────────────────────────────────────────
        try:
            import razorpay
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            rz_order = client.order.create({
                'amount': int(order.total_amount * 100),
                'currency': 'INR',
                'receipt': order.order_number,
                'payment_capture': 1,
            })
            # Pre-create a pending payment record
            Payment.objects.create(
                order=order,
                razorpay_order_id=rz_order['id'],
                gateway=Payment.Gateway.RAZORPAY,
                amount=order.total_amount,
                status=Payment.Status.PENDING,
            )
            return render(request, 'orders/razorpay_payment.html', {
                'order': order,
                'rz_order_id': rz_order['id'],
                'rz_key': settings.RAZORPAY_KEY_ID,
                'amount_paise': int(order.total_amount * 100),
            })
        except Exception as e:
            order.delete()
            messages.error(request, f'Payment gateway error: {e}')
            return redirect('carts:cart_detail')

    # ── GET ───────────────────────────────────────────────────────────────────
    return render(request, 'orders/checkout.html', {
        'cart': cart,
        'coupon': coupon,
        'indian_states': INDIAN_STATES,
        'user': request.user,
        **totals,
    })


# ── Razorpay Verify ───────────────────────────────────────────────────────────

@require_POST
def razorpay_verify(request):
    """Verify Razorpay payment signature and confirm the order."""
    rz_payment_id  = request.POST.get('razorpay_payment_id', '')
    rz_order_id    = request.POST.get('razorpay_order_id', '')
    rz_signature   = request.POST.get('razorpay_signature', '')
    order_number   = request.POST.get('order_number', '')

    order = get_object_or_404(Order, order_number=order_number)

    try:
        # Verify HMAC-SHA256 signature
        msg = f'{rz_order_id}|{rz_payment_id}'.encode()
        secret = settings.RAZORPAY_KEY_SECRET.encode()
        expected_sig = hmac.new(secret, msg, hashlib.sha256).hexdigest()

        payment = order.payment
        payment.transaction_id = rz_payment_id
        payment.razorpay_signature = rz_signature
        payment.payment_method = 'razorpay'

        if hmac.compare_digest(expected_sig, rz_signature):
            payment.status = Payment.Status.SUCCESS
            payment.save()
            order.is_paid = True
            order.status = Order.Status.CONFIRMED
            order.save(update_fields=['is_paid', 'status'])
            # Clear cart
            cart = Cart.objects.filter(user=order.user).first()
            if cart:
                cart.items.all().delete()
            request.session.pop('coupon_code', None)
            # Send emails
            try:
                send_order_confirmation_email(order)
                send_payment_success_email(order)
            except Exception:
                pass
            return redirect('orders:order_success', order_number=order.order_number)
        else:
            payment.status = Payment.Status.FAILED
            payment.save()
            return redirect('orders:order_failed', order_number=order.order_number)
    except Exception as e:
        return redirect('orders:order_failed', order_number=order.order_number)


# ── Success / Failure ─────────────────────────────────────────────────────────

@login_required
def order_success(request, order_number):
    """Show the order success page."""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_failed(request, order_number):
    """Show the payment failed page."""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_failed.html', {'order': order})


# ── Order History & Detail ────────────────────────────────────────────────────

@login_required
def order_list(request):
    """Customer: list all their orders."""
    orders = Order.objects.filter(user=request.user).select_related('payment').prefetch_related('items__product')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    """Customer: single order detail with items and payment info."""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})
