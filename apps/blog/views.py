from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Post, BlogCategory
from django.utils import timezone

def blog_list(request):
    posts = Post.objects.filter(is_published=True, publish_date__lte=timezone.now()).order_by('-publish_date')
    
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query)
        )
        
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
        
    paginator = Paginator(posts, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = BlogCategory.objects.all()
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'current_category': category_slug
    }
    return render(request, 'blog/blog_list.html', context)

def blog_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True, publish_date__lte=timezone.now())
    related_posts = Post.objects.filter(category=post.category, is_published=True).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'related_posts': related_posts
    }
    return render(request, 'blog/blog_detail.html', context)
