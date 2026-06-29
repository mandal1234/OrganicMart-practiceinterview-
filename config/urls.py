from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.views.generic import TemplateView

# (English) Main view for the Homepage of the website
# (Hindi) Website ke main home page (landing page) ka logic
def home_view(request):
    # (English) We import models here to prevent circular imports
    # (Hindi) Models ko yahan import kiya gaya hai taki error na aaye
    from apps.products.models import Product, Category, Testimonial
    from apps.blog.models import Post
    from django.utils import timezone
    
    # (English) Fetch data to display on the homepage
    # (Hindi) Home page par dikhane ke liye database se data nikalna
    featured_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    categories = Category.objects.filter(is_active=True)
    testimonials = Testimonial.objects.filter(is_active=True)
    latest_blogs = Post.objects.filter(is_published=True, publish_date__lte=timezone.now()).order_by('-publish_date')[:3]
    
    # (English) Check which products the user has added to their wishlist
    # (Hindi) Check karna ki login user ne kaunse products wishlist me daale hain
    user_wishlist_products = []
    if request.user.is_authenticated:
        # Simple list comprehension to get just the product objects
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]
        
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'testimonials': testimonials,
        'latest_blogs': latest_blogs,
        'user_wishlist_products': user_wishlist_products,
    }
    return render(request, 'home.html', context)

# (English) The main routing table for the entire Django project
# (Hindi) Poori website ke sabhi main URLs yahan define kiye gaye hain
urlpatterns = [
    path('admin/', admin.site.urls),

    # (English) Link all the individual app URLs
    # (Hindi) Har app ke apne URLs ko yahan link (include) kiya gaya hai
    path('accounts/', include('apps.accounts.urls')),
    path('products/', include('apps.products.urls')),
    path('cart/', include('apps.carts.urls')),
    path('orders/', include('apps.orders.urls')),
    path('blog/', include('apps.blog.urls')),
    
    # Additional features
    path('chatbot/', include('apps.chatbot.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('api/', include('apps.api.urls')),
    path('dashboard/', include('apps.orders.dashboard_urls')),

    # (English) Simple static pages that don't need a custom view function
    # (Hindi) Simple static pages jinke liye alag se python logic likhne ki zaroorat nahi
    path('about/', TemplateView.as_view(template_name='pages/about.html'), name='about'),
    path('careers/', TemplateView.as_view(template_name='pages/careers.html'), name='careers'),
    path('contact/', TemplateView.as_view(template_name='pages/contact.html'), name='contact'),
    path('faq/', TemplateView.as_view(template_name='pages/faq.html'), name='faq'),
    path('returns/', TemplateView.as_view(template_name='pages/returns.html'), name='returns'),
    path('shipping/', TemplateView.as_view(template_name='pages/shipping.html'), name='shipping'),
    path('privacy/', TemplateView.as_view(template_name='pages/privacy.html'), name='privacy'),
    path('seller-guide/', TemplateView.as_view(template_name='pages/seller_guide.html'), name='seller_guide'),
    path('certification/', TemplateView.as_view(template_name='pages/certification.html'), name='certification'),

    # The Home Page
    path('', home_view, name='home'),
]

# (English) Serve media files (images) during local development
# (Hindi) Local computer par testing ke waqt images (media files) dikhane ke liye
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
