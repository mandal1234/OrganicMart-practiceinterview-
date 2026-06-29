from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from .models import Product, Category, Review
from .forms import ProductForm


# Helper function to check if user is a seller / Check karna ki user seller hai ya nahi
def is_seller(user):
    return user.is_authenticated and user.role == 'SELLER'


# Customer views / Customers ke liye views

def product_list(request):
    """
    Shows a list of products with search and filtering.
    Products ki list dikhana (search aur filter ke sath).
    """
    # Get all active products / Saare active products lana
    products = Product.objects.filter(is_active=True).order_by('-created_at')

    # Get search query, category, and sorting from URL / URL se values lena
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    sort = request.GET.get('sort', 'newest')

    # If user searched for something / Agar user ne kuch search kiya hai
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(ingredients__icontains=query)
        )

    # If category is selected / Agar category select ki hai
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # Sort the products / Products ko sort karna
    sort_options = {
        'newest': '-created_at',
        'price_asc': 'price',
        'price_desc': '-price',
        'name_asc': 'name',
    }
    # Sort by selected option, default is newest / Sort karna, default 'newest' hai
    products = products.order_by(sort_options.get(sort, '-created_at'))

    # Show 12 products per page / Ek page par 12 products dikhana
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.filter(is_active=True)

    # Wishlist logic / User ke wishlist products lena
    user_wishlist_products = []
    if request.user.is_authenticated:
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]

    # Send context data to template / Template me data bhejna
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'current_category': category_slug,
        'sort': sort,
        'user_wishlist_products': user_wishlist_products,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    """
    Shows details of a single product.
    Ek product ki poori details dikhana.
    """
    # Get product or show 404 error / Product lao ya 404 error dikhao
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    # Get 4 related products from same category / Same category ke 4 aur products
    related_products = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]

    # Get reviews and calculate average rating / Reviews aur unki average rating nikalna
    reviews = product.reviews.select_related('customer').order_by('-created_at')
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    user_reviewed = False
    user_wishlist_products = []
    
    if request.user.is_authenticated:
        # Check if user already reviewed / Check karna ki user ne pehle review kiya hai ya nahi
        user_reviewed = reviews.filter(customer=request.user).exists()
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]

    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'user_reviewed': user_reviewed,
        'user_wishlist_products': user_wishlist_products,
    }
    return render(request, 'products/product_detail.html', context)


@login_required
def add_to_cart_view(request, product_id):
    """
    Redirects to cart app to add a product.
    Product ko cart me add karne ke liye carts app me bhejta hai.
    """
    from apps.carts.views import add_to_cart
    return add_to_cart(request, product_id)


@login_required
def submit_review(request, product_id):
    """
    Allows user to submit a review for a product.
    User ko product par review submit karne deta hai.
    """
    product = get_object_or_404(Product, id=product_id, is_active=True)

    # Stop duplicate reviews / Ek se zyada review rokna
    if Review.objects.filter(product=product, customer=request.user).exists():
        messages.warning(request, 'You have already reviewed this product.')
        return redirect('products:product_detail', slug=product.slug)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        # Check if rating and comment are provided / Rating aur comment check karna
        if not rating or not comment:
            messages.error(request, 'Please provide both a rating and a comment.')
            return redirect('products:product_detail', slug=product.slug)

        # Save the new review / Naya review save karna
        Review.objects.create(
            product=product,
            customer=request.user,
            rating=int(rating),
            comment=comment,
        )
        messages.success(request, 'Your review has been submitted. Thank you!')

    return redirect('products:product_detail', slug=product.slug)


# Seller views / Sellers ke liye views

@login_required
@user_passes_test(is_seller)
def seller_dashboard(request):
    """
    Shows product stats for a seller.
    Seller ke apne products ki details dikhana.
    """
    # Get all products by the current seller / Current seller ke saare products
    products = Product.objects.filter(seller=request.user).order_by('-created_at')
    total_products = products.count()
    out_of_stock = products.filter(stock=0).count()

    context = {
        'products': products,
        'total_products': total_products,
        'out_of_stock': out_of_stock,
    }
    return render(request, 'products/seller_dashboard.html', context)


@login_required
@user_passes_test(is_seller)
def seller_add_product(request):
    """
    View to let a seller add a new product.
    Naya product add karne ke liye.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, f'"{product.name}" listed successfully!')
            return redirect('products:seller_dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ProductForm()
        
    context = {
        'form': form, 
        'title': 'Add New Product'
    }
    return render(request, 'products/seller_product_form.html', context)


@login_required
@user_passes_test(is_seller)
def seller_edit_product(request, product_id):
    """
    View to edit an existing product.
    Pehle se added product ko edit karne ke liye.
    """
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{product.name}" updated successfully!')
            return redirect('products:seller_dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ProductForm(instance=product)
        
    context = {
        'form': form, 
        'title': 'Edit Product'
    }
    return render(request, 'products/seller_product_form.html', context)
