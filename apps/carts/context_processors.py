from .models import Cart

def cart_processor(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        session_key = request.session.session_key
        cart = Cart.objects.filter(session_key=session_key).first() if session_key else None
        
    count = sum(item.quantity for item in cart.items.all()) if cart else 0
    return {'cart_item_count': count}
