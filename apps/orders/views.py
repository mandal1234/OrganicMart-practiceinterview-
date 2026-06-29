"""
views.py
This file handles the checkout process, payment verification, and order history.
यह फ़ाइल चेकआउट प्रक्रिया, भुगतान सत्यापन और ऑर्डर इतिहास को संभालती है।
"""

import uuid
import hmac
import hashlib
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Coupon, Order, OrderItem, Payment
from apps.carts.models import Cart
from .emails import send_order_confirmation_email, send_payment_success_email

# Constants (स्थिरांक)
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


def _get_user_cart(request):
    """
    Get the cart for the logged-in user.
    लॉग इन किए गए उपयोगकर्ता का कार्ट प्राप्त करें।
    """
    return Cart.objects.filter(user=request.user).first()


def _calculate_order_totals(subtotal, coupon=None):
    """
    Calculate shipping, GST, discount, and grand total.
    शिपिंग, जीएसटी, छूट और कुल राशि की गणना करें।
    """
    # Free shipping if subtotal is above threshold
    # यदि सबटोटल थ्रेशोल्ड से ऊपर है तो मुफ्त शिपिंग
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = Decimal('0')
    else:
        shipping = SHIPPING_CHARGE
        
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


@login_required
def checkout(request):
    """
    Handle the checkout page and order creation.
    चेकआउट पेज और ऑर्डर बनाने को संभालें।
    """
    cart = _get_user_cart(request)
    
    # If cart is empty, redirect to cart page
    # यदि कार्ट खाली है, तो कार्ट पेज पर वापस भेजें
    if not cart or not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('carts:cart_detail')

    # Try to load coupon from session
    # सेशन से कूपन लोड करने का प्रयास करें
    coupon = None
    coupon_code = request.session.get('coupon_code')
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            request.session.pop('coupon_code', None)

    subtotal = cart.get_total()
    totals = _calculate_order_totals(subtotal, coupon)

    if request.method == 'POST':
        # Get data from the submitted form
        # सबमिट किए गए फॉर्म से डेटा प्राप्त करें
        full_name = request.POST.get('full_name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        email = request.POST.get('email', request.user.email).strip()
        address_line = request.POST.get('address_line', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        pincode = request.POST.get('pincode', '').strip()
        order_notes = request.POST.get('order_notes', '').strip()
        payment_method = request.POST.get('payment_method', 'RAZORPAY')

        # Check if all required fields are filled
        # जांचें कि क्या सभी आवश्यक फ़ील्ड भरे हुए हैं
        if not all([full_name, mobile, address_line, city, state, pincode]):
            messages.error(request, 'Please fill in all required address fields.')
            context = {
                'cart': cart, 
                'totals': totals, 
                'coupon': coupon,
                'indian_states': INDIAN_STATES,
                'form_data': request.POST,
                **totals,
            }
            return render(request, 'orders/checkout.html', context)

        # Create the order in database
        # डेटाबेस में ऑर्डर बनाएं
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

        # Move items from Cart to Order
        # कार्ट से आइटम को ऑर्डर में ले जाएं
        for item in cart.items.select_related('product').all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.get_price(),
            )
            
            # Reduce product stock
            # उत्पाद का स्टॉक कम करें
            item.product.stock = max(0, item.product.stock - item.quantity)
            item.product.save(update_fields=['stock'])

        # Handle Cash On Delivery (COD)
        # कैश ऑन डिलीवरी (COD) को संभालें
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
            
            # Clear the cart after successful order
            # सफल ऑर्डर के बाद कार्ट खाली करें
            cart.items.all().delete()
            request.session.pop('coupon_code', None)
            
            try:
                send_order_confirmation_email(order)
            except Exception:
                pass
                
            return redirect('orders:order_success', order_number=order.order_number)

        # Handle Razorpay Mock for Development
        # विकास के लिए रेज़रपे मॉक को संभालें
        razorpay_key = getattr(settings, 'RAZORPAY_KEY_ID', '')
        if not razorpay_key or razorpay_key == 'your-razorpay-key-id':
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

        # Handle Live Razorpay Payment
        # लाइव रेज़रपे भुगतान को संभालें
        try:
            import razorpay
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, getattr(settings, 'RAZORPAY_KEY_SECRET', '')))
            
            # Create Razorpay order
            # रेज़रपे ऑर्डर बनाएं
            rz_order = client.order.create({
                'amount': int(order.total_amount * 100),  # Amount in paise (पैसे में राशि)
                'currency': 'INR',
                'receipt': order.order_number,
                'payment_capture': 1,
            })
            
            Payment.objects.create(
                order=order,
                razorpay_order_id=rz_order['id'],
                gateway=Payment.Gateway.RAZORPAY,
                amount=order.total_amount,
                status=Payment.Status.PENDING,
            )
            
            context = {
                'order': order,
                'rz_order_id': rz_order['id'],
                'rz_key': settings.RAZORPAY_KEY_ID,
                'amount_paise': int(order.total_amount * 100),
            }
            return render(request, 'orders/razorpay_payment.html', context)
            
        except Exception as e:
            order.delete()  # Cancel order if payment setup fails
            messages.error(request, f'Payment gateway error: {e}')
            return redirect('carts:cart_detail')

    # Render checkout page for GET request
    # GET अनुरोध के लिए चेकआउट पेज दिखाएं
    context = {
        'cart': cart,
        'coupon': coupon,
        'indian_states': INDIAN_STATES,
        'user': request.user,
        **totals,
    }
    return render(request, 'orders/checkout.html', context)


@require_POST
def razorpay_verify(request):
    """
    Verify Razorpay payment after user completes it.
    उपयोगकर्ता द्वारा पूरा करने के बाद रेज़रपे भुगतान सत्यापित करें।
    """
    rz_payment_id = request.POST.get('razorpay_payment_id', '')
    rz_order_id = request.POST.get('razorpay_order_id', '')
    rz_signature = request.POST.get('razorpay_signature', '')
    order_number = request.POST.get('order_number', '')

    order = get_object_or_404(Order, order_number=order_number)

    try:
        # Create expected signature to verify payment
        # भुगतान सत्यापित करने के लिए अपेक्षित हस्ताक्षर बनाएं
        msg = f'{rz_order_id}|{rz_payment_id}'.encode()
        secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '').encode()
        expected_sig = hmac.new(secret, msg, hashlib.sha256).hexdigest()

        payment = order.payment
        payment.transaction_id = rz_payment_id
        payment.razorpay_signature = rz_signature
        payment.payment_method = 'razorpay'

        # Check if signature matches
        # जांचें कि क्या हस्ताक्षर मेल खाता है
        if hmac.compare_digest(expected_sig, rz_signature):
            payment.status = Payment.Status.SUCCESS
            payment.save()
            
            order.is_paid = True
            order.status = Order.Status.CONFIRMED
            order.save(update_fields=['is_paid', 'status'])
            
            # Empty the user's cart
            # उपयोगकर्ता का कार्ट खाली करें
            cart = Cart.objects.filter(user=order.user).first()
            if cart:
                cart.items.all().delete()
            request.session.pop('coupon_code', None)
            
            try:
                send_order_confirmation_email(order)
                send_payment_success_email(order)
            except Exception:
                pass
                
            return redirect('orders:order_success', order_number=order.order_number)
        else:
            # Payment failed
            # भुगतान विफल रहा
            payment.status = Payment.Status.FAILED
            payment.save()
            return redirect('orders:order_failed', order_number=order.order_number)
            
    except Exception:
        return redirect('orders:order_failed', order_number=order.order_number)


@login_required
def order_success(request, order_number):
    """
    Show success message after order completion.
    ऑर्डर पूरा होने के बाद सफलता संदेश दिखाएं।
    """
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_failed(request, order_number):
    """
    Show failure message if payment fails.
    यदि भुगतान विफल हो जाता है तो विफलता संदेश दिखाएं।
    """
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_failed.html', {'order': order})


@login_required
def order_list(request):
    """
    Show the list of past orders for the user.
    उपयोगकर्ता के लिए पिछले ऑर्डरों की सूची दिखाएं।
    """
    orders = Order.objects.filter(user=request.user).select_related('payment').prefetch_related('items__product')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    """
    Show details of a specific order.
    किसी विशिष्ट ऑर्डर का विवरण दिखाएं।
    """
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})
