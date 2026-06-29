from .models import Cart

def cart_processor(request):
    """
    Makes 'cart_item_count' available in all HTML templates.
    (Ye function 'cart_item_count' ko sabhi HTML templates mein dikhata hai.)
    """
    # Check if the user is logged in
    # (Check karo ki user logged in hai ya nahi)
    if request.user.is_authenticated:
        # Get cart for logged in user (Logged in user ka cart nikalo)
        cart = Cart.objects.filter(user=request.user).first()
    else:
        # Get cart using session key for guest user (Guest user ke liye session key se cart nikalo)
        session_key = request.session.session_key
        if session_key:
            cart = Cart.objects.filter(session_key=session_key).first()
        else:
            cart = None
        
    # Calculate the total number of items in the cart
    # (Cart mein total kitne items hain, wo calculate karo)
    count = 0
    if cart:
        for item in cart.items.all():
            count += item.quantity

    # Return this dictionary so it can be used in templates like {{ cart_item_count }}
    # (Ye dictionary return karo taaki templates mein {{ cart_item_count }} use ho sake)
    return {'cart_item_count': count}
