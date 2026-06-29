'''
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Post
from apps.accounts.models import Subscriber
import threading

def send_blog_newsletter_email(post):
    """Background task to send newsletter emails."""
    subscribers = Subscriber.objects.filter(is_active=True)
    if not subscribers.exists():
        return

    recipient_list = [sub.email for sub in subscribers]
    
    # Default to localhost if not configured
    domain = '127.0.0.1:8000'
        
    post_url = f"http://{domain}/blog/{post.slug}/"
    
    subject = f"New Article: {post.title} 🌿"
    
    context = {
        'post': post,
        'post_url': post_url,
        'domain': domain,
    }
    
    html_message = render_to_string('emails/new_blog_post.html', context)
    plain_message = strip_tags(html_message)
    
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'OrganicMart <noreply@organicmart.com>')
    
    # Send email using Bcc so recipients don't see each other's emails
    msg = EmailMultiAlternatives(
        subject=subject,
        body=plain_message,
        from_email=from_email,
        to=[from_email], # To ourselves
        bcc=recipient_list
    )
    msg.attach_alternative(html_message, "text/html")
    try:
        msg.send()
    except Exception as e:
        print(f"Error sending newsletter email: {e}")

@receiver(post_save, sender=Post)
def notify_subscribers_of_new_post(sender, instance, created, **kwargs):
    if instance.is_published and not instance.email_sent:
        # Mark as sent immediately to prevent duplicate sends during recursive saves
        Post.objects.filter(pk=instance.pk).update(email_sent=True)
        
        # Send emails in a separate thread so it doesn't block the admin save request
        email_thread = threading.Thread(target=send_blog_newsletter_email, args=(instance,))
        email_thread.start()
'''
