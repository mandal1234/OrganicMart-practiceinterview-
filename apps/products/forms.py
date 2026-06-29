from django import forms
from .models import Product, ProductImage

# Form to create or update a product / Naya product banane ya update karne ke liye form
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        # Fields to show in the form / Form me jo fields dikhane hain
        fields = [
            'category', 'name', 'description', 
            'price', 'discount_price', 'stock', 
            'sku', 'organic_certification_image', 
            'ingredients', 'benefits', 'is_active'
        ]
        
# Form to upload product images / Product ki images upload karne ke liye form
class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text']
