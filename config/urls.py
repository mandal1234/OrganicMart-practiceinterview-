from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.views.generic import TemplateView

def home_view(request):
    """Homepage view — renders the landing page template."""
    from apps.products.models import Product, Category, Testimonial
    from apps.carts.models import Wishlist
    
    featured_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    categories = Category.objects.filter(is_active=True)
    testimonials = Testimonial.objects.filter(is_active=True)
    
    user_wishlist_products = []
    if request.user.is_authenticated:
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]
        
    return render(request, 'home.html', {
        'featured_products': featured_products,
        'categories': categories,
        'testimonials': testimonials,
        'user_wishlist_products': user_wishlist_products,
    })

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('accounts/', include('apps.accounts.urls')),

    # Product catalog & seller
    path('products/', include('apps.products.urls')),

    # Shopping
    path('cart/', include('apps.carts.urls')),
    path('orders/', include('apps.orders.urls')),

    # Content
    path('blog/', include('apps.blog.urls')),
    path('chatbot/', include('apps.chatbot.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),

    # REST API
    path('api/', include('apps.api.urls')),

    # Custom Admin Dashboard
    path('dashboard/', include('apps.orders.dashboard_urls')),

    # Static Information Pages
    path('about/', TemplateView.as_view(template_name='pages/about.html'), name='about'),
    path('careers/', TemplateView.as_view(template_name='pages/careers.html'), name='careers'),
    path('contact/', TemplateView.as_view(template_name='pages/contact.html'), name='contact'),
    path('faq/', TemplateView.as_view(template_name='pages/faq.html'), name='faq'),
    path('returns/', TemplateView.as_view(template_name='pages/returns.html'), name='returns'),
    path('shipping/', TemplateView.as_view(template_name='pages/shipping.html'), name='shipping'),
    path('privacy/', TemplateView.as_view(template_name='pages/privacy.html'), name='privacy'),
    path('seller-guide/', TemplateView.as_view(template_name='pages/seller_guide.html'), name='seller_guide'),
    path('certification/', TemplateView.as_view(template_name='pages/certification.html'), name='certification'),

    # Home
    path('', home_view, name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
