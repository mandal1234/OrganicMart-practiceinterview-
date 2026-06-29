"""
serializers.py – DRF serializers for the OrganicMart REST API.
"""

from rest_framework import serializers
from apps.accounts.models import User, Address
from apps.products.models import Category, Product, ProductImage, Review
from apps.orders.models import Order, OrderItem
from apps.carts.models import Cart, CartItem


# ─── Accounts ────────────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone_number', 'date_joined']
        read_only_fields = ['id', 'date_joined', 'role']


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'street', 'city', 'state', 'postal_code', 'country', 'is_default']


# ─── Products ────────────────────────────────────────────────────────────────

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text']


class ReviewSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ['id', 'customer_name', 'rating', 'comment', 'is_verified_purchase', 'created_at']
        read_only_fields = ['id', 'customer_name', 'is_verified_purchase', 'created_at']

    def get_customer_name(self, obj):
        return obj.customer.get_full_name() or obj.customer.username


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list endpoints (no reviews)."""
    category = CategorySerializer(read_only=True)
    thumbnail = serializers.SerializerMethodField()
    current_price = serializers.DecimalField(source='get_price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'category', 'current_price', 'price',
            'discount_price', 'stock', 'thumbnail', 'is_active', 'created_at',
        ]

    def get_thumbnail(self, obj):
        first_img = obj.images.first()
        if first_img:
            request = self.context.get('request')
            return request.build_absolute_uri(first_img.image.url) if request else first_img.image.url
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full serializer for product detail endpoint (includes reviews & images)."""
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    avg_rating = serializers.SerializerMethodField()
    current_price = serializers.DecimalField(source='get_price', max_digits=10, decimal_places=2, read_only=True)
    seller_name = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'category', 'description', 'ingredients', 'benefits',
            'price', 'discount_price', 'current_price', 'stock', 'sku',
            'images', 'reviews', 'avg_rating', 'seller_name',
            'is_active', 'created_at', 'updated_at',
        ]

    def get_avg_rating(self, obj):
        from django.db.models import Avg
        result = obj.reviews.aggregate(avg=Avg('rating'))['avg']
        return round(result, 1) if result else 0.0

    def get_seller_name(self, obj):
        try:
            return obj.seller.seller_profile.business_name or obj.seller.get_full_name()
        except Exception:
            return obj.seller.username


# ─── Cart ────────────────────────────────────────────────────────────────────

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), write_only=True, source='product'
    )
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'line_total']

    def get_line_total(self, obj):
        return obj.get_cost()


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total']

    def get_total(self, obj):
        return obj.get_total()


# ─── Orders ──────────────────────────────────────────────────────────────────

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product_name', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'status', 'is_paid',
            'total_amount', 'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'order_number', 'is_paid', 'created_at', 'updated_at']
