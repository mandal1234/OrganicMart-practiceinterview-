from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import Post, BlogCategory

# blog_list: Displays a list of all published blog posts with search and category filtering
# blog_list: यह फंक्शन सभी पब्लिश्ड ब्लॉग पोस्ट्स की लिस्ट दिखाता है (सर्च और केटेगरी फिल्टर के साथ)
def blog_list(request):
    # Fetch published posts, order by publish date
    # पब्लिश्ड पोस्ट्स को लाएं और पब्लिश डेट के हिसाब से क्रम में लगाएं
    posts = Post.objects.filter(
        is_published=True, 
        publish_date__lte=timezone.now()
    ).order_by('-publish_date')
    
    # Get search query and category from URL parameters
    # URL पैरामीटर्स से सर्च क्वेरी और केटेगरी लें
    search_query = request.GET.get('q')
    category_slug = request.GET.get('category')
    
    # Filter by search query if it exists
    # अगर सर्च क्वेरी है, तो टाइटल या कंटेंट में खोजें
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) | 
            Q(content__icontains=search_query)
        )
        
    # Filter by category if a category slug is provided
    # अगर केटेगरी दी गई है, तो उसके आधार पर फिल्टर करें
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
        
    # Pagination: Show 9 posts per page
    # पेजिनेशन: एक पेज पर 9 पोस्ट्स दिखाएं
    paginator = Paginator(posts, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get all categories to display in the sidebar/menu
    # साइडबार/मेनू में दिखाने के लिए सभी केटेगरीज लाएं
    categories = BlogCategory.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': search_query,
        'current_category': category_slug
    }
    return render(request, 'blog/blog_list.html', context)

# blog_detail: Displays a single blog post
# blog_detail: यह फंक्शन एक सिंगल ब्लॉग पोस्ट को दिखाता है
def blog_detail(request, slug):
    # Get the post by slug, making sure it's published
    # slug के आधार पर पोस्ट लाएं, और चेक करें कि यह पब्लिश्ड है
    post = get_object_or_404(
        Post, 
        slug=slug, 
        is_published=True, 
        publish_date__lte=timezone.now()
    )
    
    # Get up to 3 related posts from the same category, excluding the current post
    # इसी केटेगरी की 3 अन्य (related) पोस्ट्स लाएं (मौजूदा पोस्ट को छोड़कर)
    related_posts = Post.objects.filter(
        category=post.category, 
        is_published=True,
        publish_date__lte=timezone.now()
    ).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'related_posts': related_posts
    }
    return render(request, 'blog/blog_detail.html', context)
