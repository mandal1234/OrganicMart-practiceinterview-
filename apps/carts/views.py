"""
views.py – Cart views for OrganicMart.

Handles: cart detail, add, AJAX update qty, AJAX remove, coupon apply.
"""
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.exceptions import ValidationError

from .models import Cart, CartItem, Wishlist
from apps.products.models import Product
from apps.orders.models import Coupon

# Constants for calculations (Calculation ke liye constants)
# GST rate is 5% (GST 5% lagaya gaya hai)
GST_RATE = Decimal('0.05')
# Free shipping if total is >= 500 (Agar total 500 ya usse zyada hai, toh shipping free)
FREE_SHIPPING_THRESHOLD = Decimal('500')
# Default shipping charge (Shipping ka default charge)
SHIPPING_CHARGE = Decimal('60')


def _get_or_create_cart(request):
    """
    Get the existing cart or create a new one for the user.
    (User ka maujooda cart nikalo ya naya banao.)
    """
    if request.user.is_authenticated:
        # For logged-in users, get cart by user
        # (Logged-in users ke liye user ke naam se cart dhoondo)
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        # For guest users, get cart by session key
        # (Guest users ke liye session key se cart dhoondo)
        if not request.session.session_key:
            # Create a session if it doesn't exist (Agar session nahi hai toh banao)
            request.session.create()
        cart, created = Cart.objects.get_or_create(session_key=request.session.session_key)
    
    return cart


def _cart_totals(cart, coupon=None):
    """
    Calculate subtotal, GST, shipping, discount, and final amount.
    (Subtotal, GST, shipping, discount, aur final amount calculate karo.)
    """
    # Total price of all items in cart (Cart ke sabhi items ki total price)
    subtotal = cart.get_total()
    
    # Calculate shipping: free if subtotal >= 500, else 60
    # (Shipping: 500 se upar free, varna 60 lagana hai)
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = Decimal('0')
    else:
        shipping = SHIPPING_CHARGE
        
    # Calculate GST (GST calculate karo)
    gst = (subtotal * GST_RATE).quantize(Decimal('0.01'))
    
    # Apply discount if a valid coupon is used (Agar sahi coupon hai toh discount lagao)
    discount = Decimal('0')
    if coupon and coupon.is_valid(subtotal):
        discount = coupon.calculate_discount(subtotal).quantize(Decimal('0.01'))
        
    # Final price to pay (Final amount jo pay karna hai)
    grand_total = subtotal + shipping + gst - discount
    
    # Remaining amount for free shipping (Free shipping ke liye kitne paise aur chahiye)
    remaining_for_free_shipping = max(Decimal('0'), FREE_SHIPPING_THRESHOLD - subtotal)
    
    return {
        'subtotal': subtotal,
        'shipping': shipping,
        'gst': gst,
        'discount': discount,
        'grand_total': grand_total,
        'free_shipping_threshold': FREE_SHIPPING_THRESHOLD,
        'remaining_for_free_shipping': remaining_for_free_shipping,
    }


def cart_detail(request):
    """
    Show the cart page with all items and total prices.
    (Cart page dikhao jisme sab items aur total price honge.)
    """
    cart = _get_or_create_cart(request)

    # Check if any coupon is applied in the session
    # (Check karo ki session mein koi coupon laga hai ya nahi)
    coupon = None
    coupon_code = request.session.get('coupon_code')
    coupon_error = None
    
    if coupon_code:
        try:
            # Find the active coupon with this code (Is code ka active coupon dhoondo)
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            # If not found, remove it from session (Agar nahi mila toh session se hata do)
            request.session.pop('coupon_code', None)
            coupon_code = None

    # Calculate all totals (Sabhi totals calculate karo)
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
    """
    Add a specific product to the cart.
    (Ek specific product ko cart mein add karo.)
    """
    # If user is not logged in (Agar user logged in nahi hai)
    if not request.user.is_authenticated:
        # If it's an AJAX request (Agar AJAX request hai)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'login_required': True}, status=401)
        # Otherwise redirect to login (Nahi toh login page par bhejo)
        messages.error(request, 'Please log in to add products to your cart.')
        return redirect('accounts:login')

    # Get the active product (Active product dhoondo)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Get the requested quantity (Kitni quantity add karni hai)
    quantity = request.POST.get('quantity', 1)
    quantity = max(1, int(quantity))

    # Add item or update existing item quantity (Item add karo ya maujooda quantity badhao)
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, product=product)
    
    if not item_created:
        # Increase quantity but don't exceed stock
        # (Quantity badhao par stock se zyada mat hone do)
        new_quantity = cart_item.quantity + quantity
        cart_item.quantity = min(new_quantity, product.stock)
    else:
        cart_item.quantity = min(quantity, product.stock)
        
    cart_item.save()

    # Handle AJAX response (AJAX response bhejo)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.get_total_quantity(),
            'message': f'"{product.name}" added to cart!',
        })

    # Normal response (Normal response bhejo)
    messages.success(request, f'"{product.name}" added to cart!')
    return redirect('carts:cart_detail')


@require_POST
def update_cart(request, item_id):
    """
    Update the quantity of a cart item via AJAX.
    (AJAX ke zariye cart item ki quantity update karo.)
    """
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    
    # Get the new quantity (Nayi quantity nikalo)
    quantity = int(request.POST.get('quantity', 1))

    # If quantity is less than 1, remove item (Agar quantity 1 se kam hai, toh item delete karo)
    if quantity < 1:
        item.delete()
    else:
        # Update quantity without exceeding stock (Quantity update karo bina stock exceed kiye)
        item.quantity = min(quantity, item.product.stock)
        item.save()

    # Re-apply coupon if present (Agar coupon hai toh wapas lagao)
    coupon_code = request.session.get('coupon_code')
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
        except Coupon.DoesNotExist:
            pass

    # Recalculate totals (Naye totals calculate karo)
    totals = _cart_totals(cart, coupon)

    return JsonResponse({
        'success': True,
        'item_total': float(item.get_cost()) if quantity >= 1 else 0,
        'subtotal': float(totals['subtotal']),
        'shipping': float(totals['shipping']),
        'gst': float(totals['gst']),
        'discount': float(totals['discount']),
        'grand_total': float(totals['grand_total']),
        'cart_count': cart.get_total_quantity(),
        'unique_count': cart.items.count(),
    })


@require_POST
def remove_from_cart(request, item_id):
    """
    Remove an item completely from the cart.
    (Cart se item ko poori tarah hata do.)
    """
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    
    # Delete the item (Item delete karo)
    item.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # Apply coupon logic again for new totals (Naye totals ke liye coupon logic lagao)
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
            'subtotal': float(totals['subtotal']),
            'shipping': float(totals['shipping']),
            'gst': float(totals['gst']),
            'discount': float(totals['discount']),
            'grand_total': float(totals['grand_total']),
            'cart_count': cart.get_total_quantity(),
            'unique_count': cart.items.count(),
        })

    messages.success(request, 'Item removed from cart.')
    return redirect('carts:cart_detail')


@require_POST
def apply_coupon(request):
    """
    Apply or remove a discount coupon for the cart.
    (Cart par discount coupon lagao ya hatao.)
    """
    # Get coupon code from form (Form se coupon code nikalo)
    code = request.POST.get('coupon_code', '').strip().upper()

    # If code is empty, remove coupon (Agar code khali hai, toh coupon hata do)
    if not code:
        request.session.pop('coupon_code', None)
        messages.info(request, 'Coupon removed.')
        return redirect('carts:cart_detail')

    try:
        cart = _get_or_create_cart(request)
        coupon = Coupon.objects.get(code__iexact=code, is_active=True)
        subtotal = cart.get_total()
        
        try:
            # Check if coupon is valid for this subtotal
            # (Check karo ki is subtotal par ye coupon chalega ya nahi)
            coupon.is_valid(subtotal)
            
            # Save coupon in session (Coupon ko session mein save karo)
            request.session['coupon_code'] = coupon.code
            
            # Calculate and show discount (Discount calculate karo aur message dikhao)
            discount = coupon.calculate_discount(subtotal)
            messages.success(request, f'Coupon "{coupon.code}" applied! You save ₹{discount:.0f}.')
            
        except ValidationError as e:
            # Coupon is invalid due to constraints (Coupon terms meet nahi kar raha)
            messages.error(request, e.message)
            
    except Coupon.DoesNotExist:
        # Invalid code (Code galat hai)
        messages.error(request, 'Invalid coupon code.')

    return redirect('carts:cart_detail')


@require_POST
def toggle_wishlist(request, product_id):
    """
    Add or remove a product from the user's wishlist via AJAX.
    (AJAX ke through user ki wishlist mein product add ya remove karo.)
    """
    if not request.user.is_authenticated:
        return JsonResponse({'login_required': True}, status=401)
        
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    # Check if item is already in wishlist (Check karo ki item pehle se wishlist mein hai ya nahi)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if wishlist_item:
        # Remove if it exists (Agar hai toh hata do)
        wishlist_item.delete()
        action = 'removed'
        message = f'"{product.name}" removed from your wishlist.'
    else:
        # Add if it does not exist (Agar nahi hai toh add karo)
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
    """
    Show all products in the user's wishlist.
    (User ki wishlist ke saare products dikhao.)
    """
    if not request.user.is_authenticated:
        messages.error(request, 'Please log in to view your wishlist.')
        return redirect('accounts:login')
        
    # Get all wishlist items for this user (Is user ke saare wishlist items nikalo)
    wishlist_items = request.user.wishlist.select_related('product').all()
    
    return render(request, 'carts/wishlist.html', {'wishlist_items': wishlist_items})
