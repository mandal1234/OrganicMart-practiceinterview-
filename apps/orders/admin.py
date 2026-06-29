"""
admin.py
This file registers the models with the Django Admin panel.
यह फ़ाइल मॉडल्स को Django एडमिन पैनल के साथ पंजीकृत करती है।
"""

from django.contrib import admin
from .models import Coupon, Order, OrderItem, Payment


class OrderItemInline(admin.TabularInline):
    """
    Shows order items directly inside the Order admin page.
    ऑर्डर एडमिन पेज के अंदर ऑर्डर के उत्पादों को दिखाता है।
    """
    model = OrderItem
    extra = 0  # Do not show extra empty rows (अतिरिक्त खाली पंक्तियाँ न दिखाएं)
    readonly_fields = ('product', 'quantity', 'price', 'get_line_total')
    fields = ('product', 'quantity', 'price', 'get_line_total')

    def get_line_total(self, obj):
        """
        Format the line total with 'Rs.' prefix.
        'Rs.' उपसर्ग के साथ कुल पंक्ति राशि को प्रारूपित करें।
        """
        return f"Rs. {obj.line_total}"
    
    # Change the column name in admin (एडमिन में कॉलम का नाम बदलें)
    get_line_total.short_description = 'Total'


class PaymentInline(admin.StackedInline):
    """
    Shows payment details directly inside the Order admin page.
    ऑर्डर एडमिन पेज के अंदर भुगतान विवरण को दिखाता है।
    """
    model = Payment
    extra = 0
    readonly_fields = ('transaction_id', 'gateway', 'amount', 'status', 'created_at')


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    """
    Admin configuration for Coupons.
    कूपन के लिए एडमिन कॉन्फ़िगरेशन।
    """
    list_display = ('code', 'discount_type', 'discount_value', 'used_count', 'usage_limit', 'valid_to', 'is_active')
    list_filter = ('discount_type', 'is_active')
    search_fields = ('code', 'description')
    list_editable = ('is_active',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin configuration for Orders.
    ऑर्डर्स के लिए एडमिन कॉन्फ़िगरेशन।
    """
    list_display = ('order_number', 'full_name', 'mobile', 'status', 'payment_method', 'is_paid', 'total_amount', 'created_at')
    list_filter = ('status', 'is_paid', 'payment_method', 'created_at')
    search_fields = ('order_number', 'full_name', 'mobile', 'email', 'tracking_number')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    list_editable = ('status',)
    ordering = ('-created_at',)
    
    # Show items and payments inside the order form
    # ऑर्डर फॉर्म के अंदर आइटम और भुगतान दिखाएं
    inlines = [OrderItemInline, PaymentInline]
    
    # Group fields into sections
    # फ़ील्ड्स को सेक्शन में समूहित करें
    fieldsets = (
        ('Customer Info', {
            'fields': ('user', 'full_name', 'mobile', 'email')
        }),
        ('Shipping Address', {
            'fields': ('address_line', 'city', 'state', 'pincode', 'shipping_address')
        }),
        ('Order Details', {
            'fields': ('order_number', 'order_notes', 'tracking_number', 'coupon', 'coupon_code')
        }),
        ('Financials', {
            'fields': ('subtotal', 'shipping_charge', 'gst_amount', 'discount_amount', 'total_amount')
        }),
        ('Status', {
            'fields': ('payment_method', 'status', 'is_paid', 'created_at', 'updated_at')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Payments.
    भुगतान के लिए एडमिन कॉन्फ़िगरेशन।
    """
    list_display = ('transaction_id', 'order', 'gateway', 'amount', 'status', 'created_at')
    list_filter = ('gateway', 'status')
    search_fields = ('transaction_id', 'order__order_number', 'order__full_name', 'order__mobile')
    readonly_fields = ('created_at', 'updated_at')
