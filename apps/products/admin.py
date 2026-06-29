from django.contrib import admin
from .models import Category, Product, ProductImage, Review, Testimonial


class ProductImageInline(admin.TabularInline):
    """Inline images editor on the product page."""
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text')


class ReviewInline(admin.TabularInline):
    """Show reviews inline on the product page (read-only)."""
    model = Review
    extra = 0
    readonly_fields = ('customer', 'rating', 'comment', 'is_verified_purchase', 'created_at')
    can_delete = True


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'seller', 'category', 'price', 'discount_price', 'stock', 'is_active', 'created_at')
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('name', 'description', 'sku', 'seller__username')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ProductImageInline, ReviewInline]
    list_editable = ('is_active', 'stock')
    ordering = ('-created_at',)
    fieldsets = (
        ('Basic Info', {
            'fields': ('seller', 'category', 'name', 'slug', 'description', 'sku')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'discount_price', 'stock')
        }),
        ('Organic Details', {
            'fields': ('ingredients', 'benefits', 'organic_certification_image')
        }),
        ('Visibility', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'customer', 'rating', 'is_verified_purchase', 'created_at')
    list_filter = ('rating', 'is_verified_purchase')
    search_fields = ('product__name', 'customer__username', 'comment')
    readonly_fields = ('created_at',)

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'city', 'rating', 'is_verified', 'is_active', 'created_at')
    list_filter = ('rating', 'is_verified', 'is_active')
    search_fields = ('customer_name', 'city', 'text')
    list_editable = ('is_active',)
    readonly_fields = ('created_at',)
