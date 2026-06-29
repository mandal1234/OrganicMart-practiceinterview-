"""
views.py – Cart views for OrganicMart.

Handles: cart detail, add, AJAX update qty, AJAX remove, coupon apply.
"""
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Cart, CartItem, Wishlist
from apps.products.models import Product
from apps.orders.models import Coupon

# GST rate (18% on shipping, 5% on products – we use a flat 5% for simplicity)
GST_RATE = Decimal('0.05')
FREE_SHIPPING_THRESHOLD = Decimal('500')
SHIPPING_CHARGE = Decimal('60')


def _get_or_create_cart(request):
    """Return the current cart for authenticated or anonymous users."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart


def _cart_totals(cart, coupon=None):
    """Compute subtotal, GST, shipping, discount, and grand total for the cart."""
    subtotal = cart.get_total()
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
        'free_shipping_threshold': FREE_SHIPPING_THRESHOLD,
        'remaining_for_free_shipping': max(Decimal('0'), FREE_SHIPPING_THRESHOLD - subtotal),
    }


def cart_detail(request):
    """Display the cart with totals, coupon field, and quantity controls."""
    cart = _get_or_create_cart(request)

    # Retrieve applied coupon from session
    coupon = None
    coupon_code = request.session.get('coupon_code')
    coupon_error = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            request.session.pop('coupon_code', None)
            coupon_code = None

    totals = _cart_totals(cart, coupon)

    context = {
        'cart': cart,
        'coupon': coupon,
        'coupon_code': coupon_code,
        'coupon_error': coupon_error,
        **totals,
    }
    return render(request, 'carts/cart_detail.html', context)


@require_POST
def add_to_cart(request, product_id):
    """Add a product to the cart; supports both redirect and AJAX."""
    if not request.user.is_authenticated:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'login_required': True}, status=401)
        messages.error(request, 'Please log in to add products to your cart.')
        return redirect('accounts:login')

    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    quantity = max(1, int(request.POST.get('quantity', 1)))

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity = min(cart_item.quantity + quantity, product.stock)
    else:
        cart_item.quantity = min(quantity, product.stock)
    cart_item.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.items.count(),
            'message': f'"{product.name}" added to cart!',
        })

    messages.success(request, f'"{product.name}" added to cart!')
    return redirect('carts:cart_detail')


@require_POST
def update_cart(request, item_id):
    """AJAX: update quantity of a cart item."""
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        item.delete()
    else:
        item.quantity = min(quantity, item.product.stock)
        item.save()

    coupon_code = request.session.get('coupon_code')
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            pass

    totals = _cart_totals(cart, coupon)

    return JsonResponse({
        'success': True,
        'item_total': float(item.get_cost()) if quantity >= 1 else 0,
        'subtotal': float(totals['subtotal']),
        'shipping': float(totals['shipping']),
        'gst': float(totals['gst']),
        'discount': float(totals['discount']),
        'grand_total': float(totals['grand_total']),
        'cart_count': cart.items.count(),
    })


@require_POST
def remove_from_cart(request, item_id):
    """Remove an item from the cart."""
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        coupon_code = request.session.get('coupon_code')
        coupon = None
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
            except Coupon.DoesNotExist:
                pass
        totals = _cart_totals(cart, coupon)
        return JsonResponse({
            'success': True,
            'cart_count': cart.items.count(),
            'grand_total': float(totals['grand_total']),
        })

    messages.success(request, 'Item removed from cart.')
    return redirect('carts:cart_detail')


@require_POST
def apply_coupon(request):
    """Apply or remove a coupon code from the cart session."""
    code = request.POST.get('coupon_code', '').strip().upper()

    if not code:
        request.session.pop('coupon_code', None)
        messages.info(request, 'Coupon removed.')
        return redirect('carts:cart_detail')

    try:
        cart = _get_or_create_cart(request)
        coupon = Coupon.objects.get(code__iexact=code, is_active=True)
        subtotal = cart.get_total()
        
        from django.core.exceptions import ValidationError
        try:
            coupon.is_valid(subtotal)
            request.session['coupon_code'] = coupon.code
            discount = coupon.calculate_discount(subtotal)
            messages.success(request, f'Coupon "{coupon.code}" applied! You save ₹{discount:.0f}.')
        except ValidationError as e:
            messages.error(request, e.message)
            
    except Coupon.DoesNotExist:
        messages.error(request, 'Invalid coupon code.')

    return redirect('carts:cart_detail')


@require_POST
def toggle_wishlist(request, product_id):
    """AJAX: Toggle a product in the user's wishlist."""
    if not request.user.is_authenticated:
        return JsonResponse({'login_required': True}, status=401)
        
    product = get_object_or_404(Product, id=product_id, is_active=True)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if wishlist_item:
        wishlist_item.delete()
        action = 'removed'
        message = f'"{product.name}" removed from your wishlist.'
    else:
        Wishlist.objects.create(user=request.user, product=product)
        action = 'added'
        message = f'"{product.name}" added to your wishlist!'
        
    return JsonResponse({
        'success': True,
        'action': action,
        'wishlist_count': request.user.wishlist.count(),
        'message': message,
    })


def wishlist_view(request):
    """Display the user's wishlist."""
    if not request.user.is_authenticated:
        messages.error(request, 'Please log in to view your wishlist.')
        return redirect('accounts:login')
        
    wishlist_items = request.user.wishlist.select_related('product').all()
    return render(request, 'carts/wishlist.html', {'wishlist_items': wishlist_items})
