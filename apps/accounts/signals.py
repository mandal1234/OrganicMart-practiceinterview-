from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import NewsletterEmail, Subscriber
import threading

def send_manual_newsletter_email(newsletter):
    """Background task to send manual newsletter emails."""
    subscribers = Subscriber.objects.filter(is_active=True)
    if not subscribers.exists():
        return

    recipient_list = [sub.email for sub in subscribers]
    
    context = {
        'subject': newsletter.subject,
        'content': newsletter.content,
    }
    
    html_message = render_to_string('emails/marketing_newsletter.html', context)
    plain_message = strip_tags(html_message)
    
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'OrganicMart <noreply@organicmart.com>')
    
    # Send email using Bcc so recipients don't see each other's emails
    msg = EmailMultiAlternatives(
        subject=newsletter.subject,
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

@receiver(post_save, sender=NewsletterEmail)
def notify_subscribers_of_newsletter(sender, instance, created, **kwargs):
    if not instance.is_sent:
        # Mark as sent immediately to prevent duplicate sends during recursive saves
        NewsletterEmail.objects.filter(pk=instance.pk).update(is_sent=True)
        
        # Send emails in a separate thread so it doesn't block the admin save request
        email_thread = threading.Thread(target=send_manual_newsletter_email, args=(instance,))
        email_thread.start()
