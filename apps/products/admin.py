from django.contrib import admin
from .models import Category, Product, ProductImage, Review, Testimonial

# Inline class to add images directly from Product page / Product page se images add karne ke liye
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    # Kitne extra khali image fields dikhane hain
    extra = 1
    fields = ('image', 'alt_text')


# Inline class to show reviews on Product page / Product page pe reviews dikhane ke liye
class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    # Make reviews read-only / Reviews sirf padhne ke liye, edit nahi karne ke liye
    readonly_fields = ('customer', 'rating', 'comment', 'is_verified_purchase', 'created_at')
    can_delete = True


# Registering Category model / Category ko admin me dikhana
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    # Auto-fill slug from name / Name likhte hi slug apne aap ban jaye
    prepopulated_fields = {'slug': ('name',)}


# Registering Product model / Product ko admin me dikhana
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'seller', 'category', 'price', 
        'discount_price', 'stock', 'is_active', 'created_at'
    )
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('name', 'description', 'sku', 'seller__username')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    # Use inlines for Images and Reviews / Images aur Reviews ko product page me dikhana
    inlines = [ProductImageInline, ReviewInline]
    # In list view, allow editing these fields / List view me inko direct edit karna
    list_editable = ('is_active', 'stock')
    ordering = ('-created_at',)
    
    # Organize fields in sections / Fields ko sections me divide karna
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


# Registering Review model / Review ko admin me dikhana
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'customer', 'rating', 'is_verified_purchase', 'created_at')
    list_filter = ('rating', 'is_verified_purchase')
    search_fields = ('product__name', 'customer__username', 'comment')
    readonly_fields = ('created_at',)


# Registering Testimonial model / Testimonials ko admin me dikhana
@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'city', 'rating', 'is_verified', 'is_active', 'created_at')
    list_filter = ('rating', 'is_verified', 'is_active')
    search_fields = ('customer_name', 'city', 'text')
    list_editable = ('is_active',)
    readonly_fields = ('created_at',)
