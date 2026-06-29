from django.urls import path
from . import views

app_name = 'carts'

urlpatterns = [
    path('',                            views.cart_detail,       name='cart_detail'),
    path('add/<int:product_id>/',       views.add_to_cart,       name='add_to_cart'),
    path('update/<int:item_id>/',       views.update_cart,       name='update_cart'),
    path('remove/<int:item_id>/',       views.remove_from_cart,  name='remove_from_cart'),
    path('apply-coupon/',               views.apply_coupon,      name='apply_coupon'),
    path('wishlist/',                   views.wishlist_view,     name='wishlist_view'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
]
