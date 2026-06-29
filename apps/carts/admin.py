from django.contrib import admin
from .models import Cart, CartItem, Wishlist


class CartItemInline(admin.TabularInline):
    """
    Inline model to show Cart items inside the Cart admin page.
    (Cart admin page mein cart ke items dikhane ke liye.)
    """
    model = CartItem
    extra = 0  # Do not show extra empty rows (Extra khali rows mat dikhao)
    readonly_fields = ('product', 'quantity')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Cart model.
    (Cart model ke liye admin settings.)
    """
    # Columns to show in the list view (List view mein ye columns dikhenge)
    list_display = ('id', 'user', 'session_key', 'item_count', 'created_at')
    
    # Fields that can be searched (In fields se search kiya ja sakta hai)
    search_fields = ('user__username', 'session_key')
    
    # Fields that cannot be edited (Ye fields edit nahi ki ja sakti)
    readonly_fields = ('created_at',)
    
    # Include CartItems inline (Cart ke andar CartItems dikhane ke liye)
    inlines = [CartItemInline]

    def item_count(self, obj):
        """
        Count the number of items in the cart.
        (Cart mein kitne items hain, wo count karo.)
        """
        return obj.items.count()
    
    # Change the column name in the admin panel
    # (Admin panel mein column ka naam 'Items' dikhao)
    item_count.short_description = 'Items'


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Wishlist model.
    (Wishlist model ke liye admin settings.)
    """
    # Columns to show (Kaunse columns dikhane hain)
    list_display = ('user', 'product', 'added_at')
    
    # Fields to search by (Kaunsi fields se search karna hai)
    search_fields = ('user__username', 'product__name')
    
    # Fields that cannot be edited (Jo fields edit nahi ho sakti)
    readonly_fields = ('added_at',)
