"""
views.py – DRF API views for OrganicMart.

All authenticated endpoints use JWT (via SimpleJWT).
"""

from rest_framework import generics, viewsets, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import (
    IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
)
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q

from apps.products.models import Category, Product, Review
from apps.orders.models import Order
from apps.carts.models import Cart, CartItem
from .serializers import (
    UserSerializer, CategorySerializer,
    ProductListSerializer, ProductDetailSerializer, ReviewSerializer,
    CartSerializer, CartItemSerializer, OrderSerializer,
)

User = get_user_model()


# ─── Auth / User ─────────────────────────────────────────────────────────────

class MeView(APIView):
    """GET /api/me/ – Return the authenticated user's profile."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ─── Products ────────────────────────────────────────────────────────────────

class CategoryListView(generics.ListAPIView):
    """GET /api/categories/ – List all active categories."""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class ProductListView(generics.ListAPIView):
    """
    GET /api/products/
    Supports: ?q=keyword  ?category=slug  ?sort=newest|price_asc|price_desc
    """
    serializer_class = ProductListSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'ingredients']
    ordering_fields = ['price', 'created_at', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category__slug=category)
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
        return qs


class ProductDetailView(generics.RetrieveAPIView):
    """GET /api/products/<slug>/ – Full product detail with reviews."""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'


class ReviewCreateView(generics.CreateAPIView):
    """POST /api/products/<slug>/reviews/ – Submit a review."""
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        product = Product.objects.get(slug=self.kwargs['slug'])
        if Review.objects.filter(product=product, customer=self.request.user).exists():
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('You have already reviewed this product.')
        serializer.save(customer=self.request.user, product=product)


# ─── Cart ────────────────────────────────────────────────────────────────────

class CartView(APIView):
    """GET /api/cart/ – View current user's cart."""
    permission_classes = [IsAuthenticated]

    def _get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def get(self, request):
        cart = self._get_cart(request.user)
        return Response(CartSerializer(cart, context={'request': request}).data)

    def delete(self, request):
        cart = self._get_cart(request.user)
        cart.items.all().delete()
        return Response({'detail': 'Cart cleared.'}, status=status.HTTP_204_NO_CONTENT)


class CartItemView(APIView):
    """POST /api/cart/items/ – Add item. DELETE /api/cart/items/<id>/ – Remove."""
    permission_classes = [IsAuthenticated]

    def _get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def post(self, request):
        cart = self._get_cart(request.user)
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data['product']
        quantity = serializer.validated_data.get('quantity', 1)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()
        return Response(CartSerializer(cart, context={'request': request}).data, status=status.HTTP_200_OK)

    def delete(self, request, item_id):
        cart = self._get_cart(request.user)
        item = CartItem.objects.filter(id=item_id, cart=cart).first()
        if not item:
            return Response({'detail': 'Item not found.'}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response({'detail': 'Item removed.'}, status=status.HTTP_204_NO_CONTENT)


# ─── Orders ──────────────────────────────────────────────────────────────────

class OrderListView(generics.ListAPIView):
    """GET /api/orders/ – List current user's orders."""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')


class OrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<id>/ – Single order detail."""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
