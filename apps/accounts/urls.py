from django.urls import path
from . import views

# (English) Namespace for the accounts app
# (Hindi) Is app ke sabhi URLs ko 'accounts:' ke naam se pehchana jayega
app_name = 'accounts'

urlpatterns = [
    # (English) Authentication routes
    # (Hindi) Login/Register/Logout ke URLs
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # (English) User dashboard routes
    # (Hindi) User ki profile aur purane orders ke URLs
    path('profile/', views.profile_view, name='profile'),
    path('orders/', views.order_history_view, name='order_history'),
    
    # (English) Newsletter subscription route
    # (Hindi) Newsletter subscribe karne ka URL
    path('subscribe/', views.subscribe_newsletter, name='subscribe'),
]
