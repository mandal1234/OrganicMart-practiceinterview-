from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Address, CustomerProfile, SellerProfile, Subscriber, NewsletterEmail


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for the extended User model."""
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-date_joined',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('OrganicMart Info', {'fields': ('role', 'phone_number')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('OrganicMart Info', {'fields': ('role', 'phone_number')}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'street', 'city', 'state', 'postal_code', 'is_default')
    list_filter = ('state', 'is_default')
    search_fields = ('user__username', 'street', 'city', 'postal_code')


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username', 'user__email')


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'business_name', 'organic_certification_number')
    search_fields = ('user__username', 'business_name', 'organic_certification_number')

from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import get_connection, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .forms import SendNewsletterForm

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at', 'is_active')
    search_fields = ('email',)
    list_filter = ('is_active', 'subscribed_at')
    
    # (English) Tell Django to use our custom HTML template for the Subscriber list page
    # (Hindi) Django ko batana ki Subscriber list page ke liye humara custom HTML (jisme button hai) use kare.
    change_list_template = 'admin/accounts/subscriber/change_list.html'

    # (English) Add our custom URL for the "Send Newsletter" page
    # (Hindi) "Send Newsletter" page ke liye naya custom URL add karna
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('send-newsletter/', self.admin_site.admin_view(self.send_newsletter_view), name='send_newsletter'),
        ]
        return custom_urls + urls

    # (English) The logic that runs when Admin visits the "Send Newsletter" page
    # (Hindi) Jab admin "Send Newsletter" page par jayega, toh yeh function chalega
    def send_newsletter_view(self, request):
        if request.method == 'POST':
            form = SendNewsletterForm(request.POST)
            if form.is_valid():
                subject = form.cleaned_data['subject']
                message_content = form.cleaned_data['message']
                
                subscribers = Subscriber.objects.filter(is_active=True)
                
                # (English) We use get_connection() to open a single connection to the SMTP server.
                # This is much faster than opening a new connection for every single email.
                # (Hindi) Hum get_connection() use kar rahe hain taki server se ek hi baar connection baney.
                # Isse emails bahut jaldi jayenge.
                connection = get_connection()
                
                success_count = 0
                failed_emails = []
                
                from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'OrganicMart <noreply@organicmart.com>')

                # (English) Loop through all active subscribers
                # (Hindi) Sabhi active subscribers ko ek-ek karke email bhejenge
                for sub in subscribers:
                    context = {'subject': subject, 'content': message_content}
                    html_message = render_to_string('emails/marketing_newsletter.html', context)
                    plain_message = strip_tags(html_message)
                    
                    email = EmailMultiAlternatives(
                        subject=subject,
                        body=plain_message,
                        from_email=from_email,
                        to=[sub.email],
                        connection=connection
                    )
                    email.attach_alternative(html_message, "text/html")
                    
                    try:
                        email.send(fail_silently=False)
                        success_count += 1
                    except Exception as e:
                        # (English) If sending fails, we log the email address and continue to the next
                        # (Hindi) Agar email bhejna fail ho jaye, toh hum email id note kar lenge aur aage badhenge
                        failed_emails.append(sub.email)
                        print(f"Failed to send to {sub.email}: {e}")
                
                # (English) Show success message to the admin
                # (Hindi) Admin ko success message dikhana
                msg = f"Newsletter sent successfully to {success_count} subscribers."
                if failed_emails:
                    msg += f" Failed to send to {len(failed_emails)} subscribers: {', '.join(failed_emails)}"
                    messages.warning(request, msg)
                else:
                    messages.success(request, msg)
                    
                return redirect('admin:accounts_subscriber_changelist')
        else:
            form = SendNewsletterForm()

        context = {
            'form': form,
            'title': 'Send Custom Newsletter',
            'opts': self.model._meta,
        }
        return render(request, 'admin/accounts/subscriber/send_newsletter.html', context)

@admin.register(NewsletterEmail)
class NewsletterEmailAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_at', 'is_sent')
    list_filter = ('is_sent',)
    search_fields = ('subject', 'content')
    readonly_fields = ('is_sent',)
