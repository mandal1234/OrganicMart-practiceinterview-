from .models import Category

def category_processor(request):
    categories = Category.objects.filter(is_active=True)
    return {'global_categories': categories}
