from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from .models import Product, Category, Review
from .forms import ProductForm


# ─── Helpers ────────────────────────────────────────────────────────────────

def is_seller(user):
    return user.is_authenticated and user.role == 'SELLER'


# ─── Customer-facing views ──────────────────────────────────────────────────

def product_list(request):
    """Filterable, searchable product listing with pagination."""
    products = Product.objects.filter(is_active=True).order_by('-created_at')

    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    sort = request.GET.get('sort', 'newest')

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(ingredients__icontains=query)
        )

    if category_slug:
        products = products.filter(category__slug=category_slug)

    # Sorting options
    sort_map = {
        'newest':     '-created_at',
        'price_asc':  'price',
        'price_desc': '-price',
        'name_asc':   'name',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    categories = Category.objects.filter(is_active=True)

    user_wishlist_products = []
    if request.user.is_authenticated:
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]

    return render(request, 'products/product_list.html', {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'current_category': category_slug,
        'sort': sort,
        'user_wishlist_products': user_wishlist_products,
    })


def product_detail(request, slug):
    """Product detail page with reviews."""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]

    reviews = product.reviews.select_related('customer').order_by('-created_at')
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    # Check if current user already reviewed this product
    user_reviewed = False
    user_wishlist_products = []
    if request.user.is_authenticated:
        user_reviewed = reviews.filter(customer=request.user).exists()
        user_wishlist_products = [item.product for item in request.user.wishlist.select_related('product').all()]

    return render(request, 'products/product_detail.html', {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'user_reviewed': user_reviewed,
        'user_wishlist_products': user_wishlist_products,
    })


@login_required
def add_to_cart_view(request, product_id):
    """Redirect add-to-cart from product detail form to cart app."""
    from apps.carts.views import add_to_cart
    return add_to_cart(request, product_id)


@login_required
def submit_review(request, product_id):
    """Submit a star rating + comment for a product."""
    product = get_object_or_404(Product, id=product_id, is_active=True)

    # Prevent duplicate reviews
    if Review.objects.filter(product=product, customer=request.user).exists():
        messages.warning(request, 'You have already reviewed this product.')
        return redirect('products:product_detail', slug=product.slug)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        if not rating or not comment:
            messages.error(request, 'Please provide both a rating and a comment.')
            return redirect('products:product_detail', slug=product.slug)

        Review.objects.create(
            product=product,
            customer=request.user,
            rating=int(rating),
            comment=comment,
        )
        messages.success(request, 'Your review has been submitted. Thank you!')

    return redirect('products:product_detail', slug=product.slug)


# ─── Seller views ───────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_seller)
def seller_dashboard(request):
    """Seller dashboard showing product stats."""
    products = Product.objects.filter(seller=request.user).order_by('-created_at')
    total_products = products.count()
    out_of_stock = products.filter(stock=0).count()

    return render(request, 'products/seller_dashboard.html', {
        'products': products,
        'total_products': total_products,
        'out_of_stock': out_of_stock,
    })


@login_required
@user_passes_test(is_seller)
def seller_add_product(request):
    """Form to add a new product listing."""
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
    return render(request, 'products/seller_product_form.html', {'form': form, 'title': 'Add New Product'})


@login_required
@user_passes_test(is_seller)
def seller_edit_product(request, product_id):
    """Edit an existing product listing."""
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
    return render(request, 'products/seller_product_form.html', {'form': form, 'title': 'Edit Product'})
