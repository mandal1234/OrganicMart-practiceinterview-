"""
models.py
This file contains the database tables (models) for Orders, Coupons, and Payments.
यह फ़ाइल Orders, Coupons, और Payments के लिए डेटाबेस टेबल (models) को परिभाषित करती है।
"""

import uuid
from decimal import Decimal
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

from apps.accounts.models import User, Address
from apps.products.models import Product


class Coupon(models.Model):
    """
    Model for discount coupons.
    डिस्काउंट कूपन के लिए मॉडल।
    """
    class DiscountType(models.TextChoices):
        FLAT = 'FLAT', 'Flat Amount (Rs.)'
        PERCENTAGE = 'PERCENTAGE', 'Percentage (%)'

    code = models.CharField(max_length=30, unique=True, db_index=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=15, choices=DiscountType.choices, default=DiscountType.FLAT)
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)  # Value in Rs. or %
    min_order_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Max discount cap for percentage coupons")
    usage_limit = models.PositiveIntegerField(default=1, help_text="Max times this coupon can be used")
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} ({self.discount_type}: {self.discount_value})"

    def is_valid(self, cart_total):
        """
        Check if the coupon can be applied to the cart.
        चेक करें कि क्या कूपन कार्ट पर लागू किया जा सकता है।
        """
        now = timezone.now()
        
        if not self.is_active:
            raise ValidationError("This coupon is no longer active.")  # कूपन सक्रिय नहीं है
        
        if now < self.valid_from:
            raise ValidationError("This coupon is not valid yet.")  # कूपन अभी मान्य नहीं है
        
        if now > self.valid_to:
            raise ValidationError("This coupon has expired.")  # कूपन समाप्त हो गया है
            
        if self.used_count >= self.usage_limit:
            raise ValidationError("This coupon has reached its usage limit.")  # कूपन उपयोग सीमा पार कर चुका है
            
        if cart_total < self.min_order_amount:
            raise ValidationError(f"This coupon requires a minimum order amount of ₹{self.min_order_amount}.")  # न्यूनतम ऑर्डर राशि आवश्यक है
            
        return True

    def calculate_discount(self, cart_total):
        """
        Calculate the exact discount amount.
        सटीक छूट राशि की गणना करें।
        """
        if self.discount_type == self.DiscountType.FLAT:
            # Return either the flat discount or cart total, whichever is smaller
            # फ्लैट डिस्काउंट या कार्ट टोटल में से जो भी कम हो उसे लौटाएं
            return min(self.discount_value, cart_total)
        else:
            # Calculate percentage discount
            # प्रतिशत छूट की गणना करें
            discount = (cart_total * self.discount_value) / Decimal('100')
            if self.max_discount:
                discount = min(discount, self.max_discount)
            return discount


class Order(models.Model):
    """
    Model to store customer order details.
    ग्राहक के ऑर्डर विवरण को स्टोर करने के लिए मॉडल।
    """
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        PACKED = 'PACKED', 'Packed'
        SHIPPED = 'SHIPPED', 'Shipped'
        OUT_DELIVERY = 'OUT_FOR_DELIVERY', 'Out For Delivery'
        DELIVERED = 'DELIVERED', 'Delivered'
        CANCELLED = 'CANCELLED', 'Cancelled'
        RETURNED = 'RETURNED', 'Returned'

    class PaymentMethod(models.TextChoices):
        RAZORPAY = 'RAZORPAY', 'Razorpay (UPI/Card/NetBanking/Wallet)'
        COD = 'COD', 'Cash On Delivery'

    # Customer and Address references (ग्राहक और पता)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    shipping_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipping_orders')
    
    # Snapshot of address details (in case the address object is deleted later)
    # पते के विवरण का स्नैपशॉट (ताकि बाद में पता डिलीट होने पर भी ऑर्डर में पता रहे)
    full_name = models.CharField(max_length=200, blank=True)
    mobile = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    address_line = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    order_notes = models.TextField(blank=True)

    # Order tracking information (ऑर्डर ट्रैकिंग जानकारी)
    order_number = models.CharField(max_length=20, unique=True, db_index=True)
    tracking_number = models.CharField(max_length=100, blank=True)

    # Financial details (वित्तीय विवरण)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_charge = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    gst_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Coupon details (कूपन विवरण)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True)
    coupon_code = models.CharField(max_length=30, blank=True)

    # Status and payment information (स्थिति और भुगतान जानकारी)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.RAZORPAY)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    is_paid = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number} - {self.user.email}"

    @staticmethod
    def generate_order_number():
        """
        Create a unique 8-character order number.
        एक अद्वितीय 8-अक्षरों वाला ऑर्डर नंबर बनाएं।
        """
        random_hex = uuid.uuid4().hex[:8].upper()
        return f"OM-{random_hex}"


class OrderItem(models.Model):
    """
    Model for individual products in an order.
    ऑर्डर में अलग-अलग उत्पादों के लिए मॉडल।
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Price when ordered

    @property
    def line_total(self):
        """
        Calculate total price for this item (Price * Quantity).
        इस उत्पाद की कुल कीमत की गणना करें।
        """
        current_price = self.price or 0
        return current_price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name} @ Rs.{self.price or 0}"


class Payment(models.Model):
    """
    Model to track payment transactions for orders.
    ऑर्डर के भुगतान लेनदेन को ट्रैक करने के लिए मॉडल।
    """
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    class Gateway(models.TextChoices):
        RAZORPAY = 'RAZORPAY', 'Razorpay'
        COD = 'COD', 'Cash On Delivery'
        MOCK = 'MOCK', 'Mock (Dev)'

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    transaction_id = models.CharField(max_length=150, blank=True, db_index=True)
    razorpay_order_id = models.CharField(max_length=150, blank=True)
    razorpay_signature = models.CharField(max_length=300, blank=True)
    gateway = models.CharField(max_length=20, choices=Gateway.choices, default=Gateway.RAZORPAY)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField(max_length=50, blank=True, help_text="e.g. upi, card, netbanking, wallet")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.gateway} | {self.transaction_id} | {self.status}"
