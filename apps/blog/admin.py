from django.contrib import admin
from .models import BlogCategory, Tag, Post

# Register BlogCategory to the Django Admin Panel
# ब्लॉग केटेगरी को एडमिन पैनल में रजिस्टर करें
@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    prepopulated_fields = {'slug': ('name',)}

    # Function to display total posts inside a category
    # एक केटेगरी के अंदर कितनी पोस्ट्स हैं, वह दिखाने का फंक्शन
    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = 'Posts'

# Register Tag to the Django Admin Panel
# टैग्स को एडमिन पैनल में रजिस्टर करें
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

# Register Post to the Django Admin Panel
# ब्लॉग पोस्ट को एडमिन पैनल में रजिस्टर करें
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    # Fields to display in the list view
    # लिस्ट व्यू में कौन-कौन से फील्ड्स दिखेंगे
    list_display = ('title', 'author', 'category', 'is_published', 'publish_date', 'created_at')
    
    # Enable filtering by these fields on the right side
    # दायीं तरफ इन फील्ड्स से फिल्टर करने की सुविधा
    list_filter = ('is_published', 'category', 'publish_date')
    
    # Enable search by title, content, and author's username
    # टाइटल, कंटेंट या लेखक के यूजरनेम से खोजने की सुविधा
    search_fields = ('title', 'content', 'author__username')
    
    # Automatically fill slug from title
    # टाइटल लिखते ही slug अपने आप भर जाएगा
    prepopulated_fields = {'slug': ('title',)}
    
    # Fields that cannot be edited
    # वे फील्ड्स जिन्हें बदला नहीं जा सकता
    readonly_fields = ('created_at', 'updated_at')
    
    # Fields that can be edited directly from the list view
    # लिस्ट व्यू से ही एडिट होने वाले फील्ड्स
    list_editable = ('is_published',)
    
    # Better interface to select many-to-many tags
    # टैग्स (many-to-many) चुनने का बेहतर इंटरफ़ेस
    filter_horizontal = ('tags',)
    
    # Order by publish date, newest first
    # पब्लिश डेट के हिसाब से क्रम (नई पोस्ट पहले)
    ordering = ('-publish_date',)
    
    # Group fields into sections on the edit page
    # एडिट पेज पर फील्ड्स को सेक्शन (ग्रुप) में बांटें
    fieldsets = (
        ('Content', {
            'fields': ('author', 'category', 'tags', 'title', 'slug', 'content', 'featured_image')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Publishing', {
            'fields': ('is_published', 'publish_date', 'created_at', 'updated_at')
        }),
    )
