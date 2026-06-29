"""
models.py – Orders, OrderItems, Payments, and Coupons for OrganicMart.

Design decisions:
- Order holds all financial breakdown (subtotal, GST, shipping, discount, grand total)
- Payment stores full gateway metadata for reconciliation
- Coupon supports both flat (Rs.50 off) and percentage (10% off) discounts
- Order status follows the full logistics lifecycle
"""
import uuid
from decimal import Decimal
from django.db import models
from apps.accounts.models import User, Address
from apps.products.models import Product


# ── Coupon ────────────────────────────────────────────────────────────────────

class Coupon(models.Model):
    """Discount coupon codes for checkout."""

    class DiscountType(models.TextChoices):
        FLAT = 'FLAT', 'Flat Amount (Rs.)'
        PERCENTAGE = 'PERCENTAGE', 'Percentage (%)'

    code = models.CharField(max_length=30, unique=True, db_index=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=15, choices=DiscountType.choices, default=DiscountType.FLAT)
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)  # Rs. or %
    min_order_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True,
                                        help_text="Max discount cap for percentage coupons")
    usage_limit = models.PositiveIntegerField(default=1, help_text="Max times this coupon can be used")
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} ({self.discount_type}: {self.discount_value})"

    def is_valid(self, cart_total):
        """Check if coupon is usable for the given cart total."""
        from django.utils import timezone
        from django.core.exceptions import ValidationError
        now = timezone.now()
        
        if not self.is_active:
            raise ValidationError("This coupon is no longer active.")
        if now < self.valid_from:
            raise ValidationError("This coupon is not valid yet.")
        if now > self.valid_to:
            raise ValidationError("This coupon has expired.")
        if self.used_count >= self.usage_limit:
            raise ValidationError("This coupon has reached its usage limit.")
        if cart_total < self.min_order_amount:
            raise ValidationError(f"This coupon requires a minimum order amount of ₹{self.min_order_amount}.")
            
        return True

    def calculate_discount(self, cart_total):
        """Return the discount amount (Decimal) for a given cart total."""
        if self.discount_type == self.DiscountType.FLAT:
            return min(self.discount_value, cart_total)
        else:  # PERCENTAGE
            discount = (cart_total * self.discount_value) / Decimal('100')
            if self.max_discount:
                discount = min(discount, self.max_discount)
            return discount


# ── Order ─────────────────────────────────────────────────────────────────────

class Order(models.Model):
    """A customer order with full financial breakdown."""

    class Status(models.TextChoices):
        PENDING      = 'PENDING',         'Pending'
        CONFIRMED    = 'CONFIRMED',        'Confirmed'
        PACKED       = 'PACKED',           'Packed'
        SHIPPED      = 'SHIPPED',          'Shipped'
        OUT_DELIVERY = 'OUT_FOR_DELIVERY', 'Out For Delivery'
        DELIVERED    = 'DELIVERED',        'Delivered'
        CANCELLED    = 'CANCELLED',        'Cancelled'
        RETURNED     = 'RETURNED',         'Returned'

    class PaymentMethod(models.TextChoices):
        RAZORPAY = 'RAZORPAY', 'Razorpay (UPI/Card/NetBanking/Wallet)'
        COD      = 'COD',      'Cash On Delivery'

    # Customer & address
    user             = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    shipping_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='shipping_orders')
    # Inline address snapshot (in case address is deleted later)
    full_name    = models.CharField(max_length=200, blank=True)
    mobile       = models.CharField(max_length=15, blank=True)
    email        = models.EmailField(blank=True)
    address_line = models.TextField(blank=True)
    city         = models.CharField(max_length=100, blank=True)
    state        = models.CharField(max_length=100, blank=True)
    pincode      = models.CharField(max_length=10, blank=True)
    order_notes  = models.TextField(blank=True)

    # Order identification
    order_number    = models.CharField(max_length=20, unique=True, db_index=True)
    tracking_number = models.CharField(max_length=100, blank=True)

    # Financial breakdown
    subtotal        = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_charge = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    gst_amount      = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount    = models.DecimalField(max_digits=10, decimal_places=2)

    # Coupon
    coupon      = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True)
    coupon_code = models.CharField(max_length=30, blank=True)  # snapshot

    # Status
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.RAZORPAY)
    status         = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    is_paid        = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number} – {self.user.email}"

    @staticmethod
    def generate_order_number():
        """Generate a unique order number like OM-A3B2C1D4."""
        return 'OM-' + uuid.uuid4().hex[:8].upper()


# ── OrderItem ─────────────────────────────────────────────────────────────────

class OrderItem(models.Model):
    """Individual line item within an order."""
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product  = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price    = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # unit price at time of order

    @property
    def line_total(self):
        """Calculate line total; handles None price gracefully."""
        return (self.price or 0) * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name} @ Rs.{self.price or 0}"


# ── Payment ───────────────────────────────────────────────────────────────────

class Payment(models.Model):
    """Payment record linked to an order."""

    class Status(models.TextChoices):
        PENDING  = 'PENDING',  'Pending'
        SUCCESS  = 'SUCCESS',  'Success'
        FAILED   = 'FAILED',   'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    class Gateway(models.TextChoices):
        RAZORPAY = 'RAZORPAY', 'Razorpay'
        COD      = 'COD',      'Cash On Delivery'
        MOCK     = 'MOCK',     'Mock (Dev)'

    order              = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    transaction_id     = models.CharField(max_length=150, blank=True, db_index=True)
    razorpay_order_id  = models.CharField(max_length=150, blank=True)
    razorpay_signature = models.CharField(max_length=300, blank=True)
    gateway            = models.CharField(max_length=20, choices=Gateway.choices, default=Gateway.RAZORPAY)
    amount             = models.DecimalField(max_digits=10, decimal_places=2)
    status             = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method     = models.CharField(max_length=50, blank=True,
                                           help_text="e.g. upi, card, netbanking, wallet")
    created_at         = models.DateTimeField(auto_now_add=True)
    updated_at         = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.gateway} | {self.transaction_id} | {self.status}"
