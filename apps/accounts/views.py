from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm
from apps.orders.models import Order
from .models import Subscriber

# (English) View to handle new user registration
# (Hindi) Naye user account banane ka logic
def register_view(request):
    # (English) If user is already logged in, send them to the home page
    # (Hindi) Agar user pehle se login hai, toh use home page par bhej do
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # (English) Log the user in immediately after successful registration
            # (Hindi) Account banne ke baad user ko turant login karwa do
            login(request, user)
            messages.success(request, f'Welcome to OrganicMart, {user.first_name or user.username}! 🌿')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
        
    return render(request, 'accounts/register.html', {'form': form})


# (English) View to handle user login
# (Hindi) User ko login karne ka logic
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        # (English) Django's built-in form makes authentication very easy
        # (Hindi) Django ka built-in form login process ko aasaan banata hai
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}! 🌿')
            
            # (English) Redirect to the page they were trying to visit, or home
            # (Hindi) User jis page par jana chahta tha, wahi bhej do, warna home page par
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
        
    return render(request, 'accounts/login.html', {'form': form})


# (English) View to log the user out
# (Hindi) User ko system se bahar nikalne ka logic
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out. See you soon!')
    return redirect('accounts:login')


# (English) View to display and update the user's profile
# (Hindi) User ko uski profile dikhane aur update karne ka logic
@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        # (English) Manually update simple fields
        # (Hindi) Form ki jagah directly request.POST se data utha kar save karna (simple approach)
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')
        
    return render(request, 'accounts/profile.html', {'user': user})


# (English) View to show the user's past orders
# (Hindi) User ke purane orders dikhane ka logic
@login_required
def order_history_view(request):
    # (English) Get all orders for this user, newest first
    # (Hindi) Is user ke saare orders nikalna, sabse naye wale pehle
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/order_history.html', {'orders': orders})


# (English) View to handle newsletter subscriptions from the footer
# (Hindi) Footer se newsletter subscribe karne ka logic
def subscribe_newsletter(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            # (English) Check if they are already subscribed
            # (Hindi) Check karna ki email pehle se database me hai ya nahi
            if Subscriber.objects.filter(email=email).exists():
                messages.info(request, "You are already subscribed to our newsletter!")
            else:
                Subscriber.objects.create(email=email)
                messages.success(request, "Thank you for subscribing to our newsletter! 🌿")
        else:
            messages.error(request, "Please provide a valid email address.")
    
    # (English) Send them back to whichever page they clicked 'subscribe' from
    # (Hindi) Subscribe karne ke baad user ko usi page par wapis bhej do jahan wo tha
    next_url = request.META.get('HTTP_REFERER', '/')
    return redirect(next_url)
