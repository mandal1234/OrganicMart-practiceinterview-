from django.contrib import admin
from .models import Coupon, Order, OrderItem, Payment


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'line_total')
    fields = ('product', 'quantity', 'price', 'line_total')

    def line_total(self, obj):
        return f"Rs. {obj.line_total}"
    line_total.short_description = 'Total'


class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    readonly_fields = ('transaction_id', 'gateway', 'amount', 'status', 'created_at')


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_type', 'discount_value', 'used_count', 'usage_limit', 'valid_to', 'is_active')
    list_filter = ('discount_type', 'is_active')
    search_fields = ('code', 'description')
    list_editable = ('is_active',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'full_name', 'mobile', 'status', 'payment_method', 'is_paid', 'total_amount', 'created_at')
    list_filter = ('status', 'is_paid', 'payment_method', 'created_at')
    search_fields = ('order_number', 'full_name', 'mobile', 'email', 'tracking_number')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    list_editable = ('status',)
    ordering = ('-created_at',)
    inlines = [OrderItemInline, PaymentInline]
    fieldsets = (
        ('Customer Info', {'fields': ('user', 'full_name', 'mobile', 'email')}),
        ('Shipping Address', {'fields': ('address_line', 'city', 'state', 'pincode', 'shipping_address')}),
        ('Order Details', {'fields': ('order_number', 'order_notes', 'tracking_number', 'coupon', 'coupon_code')}),
        ('Financials', {'fields': ('subtotal', 'shipping_charge', 'gst_amount', 'discount_amount', 'total_amount')}),
        ('Status', {'fields': ('payment_method', 'status', 'is_paid', 'created_at', 'updated_at')}),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'order', 'gateway', 'amount', 'status', 'created_at')
    list_filter = ('gateway', 'status')
    search_fields = ('transaction_id', 'order__order_number', 'order__full_name', 'order__mobile')
    readonly_fields = ('created_at', 'updated_at')
