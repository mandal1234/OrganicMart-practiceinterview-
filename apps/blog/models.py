from django.db import models
from django.utils.text import slugify
from apps.accounts.models import User
from ckeditor_uploader.fields import RichTextUploadingField

# BlogCategory Model: Represents a category for a blog post
# BlogCategory Model: यह मॉडल ब्लॉग पोस्ट की केटेगरी को दर्शाता है
class BlogCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name_plural = "Blog Categories"

    def save(self, *args, **kwargs):
        # Auto-generate slug from name if it's empty
        # अगर slug खाली है, तो name से अपने आप slug बना लें
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        # Return the category name in admin and other views
        # एडमिन और अन्य जगहों पर केटेगरी का नाम दिखाएँ
        return self.name

# Tag Model: Represents keywords associated with a blog post
# Tag Model: यह मॉडल ब्लॉग पोस्ट से जुड़े कीवर्ड्स (tags) को दर्शाता है
class Tag(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        # Auto-generate slug from name if it's empty
        # अगर slug खाली है, तो name से अपने आप slug बना लें
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# Post Model: Represents a single blog post
# Post Model: यह मॉडल एक ब्लॉग पोस्ट को दर्शाता है
class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blog_posts")
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, related_name="posts")
    tags = models.ManyToManyField(Tag, blank=True)
    
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    content = RichTextUploadingField()
    featured_image = models.ImageField(upload_to="blog/images/", blank=True, null=True)
    
    # SEO Fields
    # एसईओ के लिए फील्ड्स
    meta_title = models.CharField(max_length=255, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    
    # Publishing Settings
    # पब्लिश करने की सेटिंग्स
    is_published = models.BooleanField(default=True)
    email_sent = models.BooleanField(default=False)
    publish_date = models.DateTimeField()
    
    # Timestamps
    # समय (Timestamps)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate slug from title if it's empty
        # अगर slug खाली है, तो title से अपने आप slug बना लें
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
