from django.urls import path
from . import views

# Namespace for the app URLs
# (Is app ki URLs ke liye namespace)
app_name = 'carts'

urlpatterns = [
    # Cart Pages (Cart ke pages)
    path('', views.cart_detail, name='cart_detail'),
    
    # Add a product to the cart (Product ko cart mein add karna)
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    
    # Update item quantity in cart (Cart mein item ki quantity update karna)
    path('update/<int:item_id>/', views.update_cart, name='update_cart'),
    
    # Remove item from cart (Cart se item hatana)
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Apply a discount coupon (Discount coupon lagana)
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
    
    # Wishlist Pages (Wishlist ke pages)
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
    
    # Add/Remove from wishlist (Wishlist mein add ya remove karna)
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
]
