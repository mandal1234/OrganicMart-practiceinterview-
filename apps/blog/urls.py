from django.urls import path
from . import views

# Set app_name to properly namespace these URLs
# ऐप का नाम सेट करें ताकि इन URLs को आसानी से पहचाना जा सके
app_name = 'blog'

urlpatterns = [
    # Main blog list view URL
    # मुख्य ब्लॉग लिस्ट का URL
    path('', views.blog_list, name='blog_list'),
    
    # Detail view for a specific blog post (identified by its slug)
    # किसी खास ब्लॉग पोस्ट का URL (slug के जरिये)
    path('<slug:slug>/', views.blog_detail, name='blog_detail'),
]
