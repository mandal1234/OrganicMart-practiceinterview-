from django.db import models
from django.utils.text import slugify
from apps.accounts.models import User

# Category model to group products / Product categories store karne ke liye
class Category(models.Model):
    name = models.CharField(max_length=100)
    # URL friendly name / URL me dikhane ke liye naam
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    # Is category active? / Kya yeh category active hai?
    is_active = models.BooleanField(default=True)

    class Meta:
        # Django admin me sahi naam dikhane ke liye
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        # Auto-generate slug if it's empty / Agar slug nahi hai to name se banao
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# Product model to store items / Product details store karne ke liye
class Product(models.Model):
    # Only users with 'SELLER' role can be sellers / Sirf sellers hi product add kar sakte hain
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="products", 
        limit_choices_to={'role': 'SELLER'}
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name="products"
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Discounted price if available / Agar discount hai to yeh price
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    # Stock Keeping Unit for unique identification / Unique product id (SKU)
    sku = models.CharField(max_length=100, unique=True)
    
    organic_certification_image = models.ImageField(upload_to="certifications/", blank=True, null=True)
    ingredients = models.TextField(blank=True, null=True)
    benefits = models.TextField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate slug if it's empty / Agar slug nahi hai to name se banao
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def get_price(self):
        # Return discount price if available, else original price
        # Agar discount price hai to wo return karo, warna original price
        if self.discount_price:
            return self.discount_price
        return self.price

    def __str__(self):
        return self.name


# ProductImage model for multiple images per product / Ek product ki multiple images ke liye
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    alt_text = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.product.name} Image"


# Review model for product ratings / Product reviews aur ratings ke liye
class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")
    # Choices from 1 to 5 / 1 se 5 tak rating
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    rating = models.PositiveIntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    # Check if the user bought the product / Check karna ki user ne sach me buy kiya hai ya nahi
    is_verified_purchase = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} - {self.product.name} ({self.rating}/5)"


# Testimonial model for general feedback / Customers ke general reviews (testimonials) ke liye
class Testimonial(models.Model):
    customer_name = models.CharField(max_length=100)
    city = models.CharField(max_length=100, blank=True, null=True)
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    text = models.TextField()
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    rating = models.PositiveIntegerField(default=5, choices=RATING_CHOICES)
    is_verified = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Show newest first / Sabse naye reviews pehle dikhane ke liye
        ordering = ['-created_at']

    def __str__(self):
        return f"Testimonial by {self.customer_name}"
