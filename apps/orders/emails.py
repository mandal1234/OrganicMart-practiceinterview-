"""
emails.py – Transactional email helpers for OrganicMart.

Uses Django's EmailMultiAlternatives to send HTML+plain text emails.
Configure EMAIL_* settings in .env / settings.py.
"""
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings


def _send_email(subject, to_email, template_name, context):
    """Generic email sender using HTML template + plain text fallback."""
    html_content = render_to_string(f'emails/{template_name}.html', context)
    text_content = render_to_string(f'emails/{template_name}.txt', context)
    msg = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'OrganicMart <noreply@organicmart.com>'),
        to=[to_email],
    )
    msg.attach_alternative(html_content, 'text/html')
    msg.send(fail_silently=True)


def send_order_confirmation_email(order):
    """Send order confirmation email to customer."""
    _send_email(
        subject=f'Order Confirmed #{order.order_number} – OrganicMart',
        to_email=order.email or order.user.email,
        template_name='order_confirmation',
        context={'order': order},
    )


def send_payment_success_email(order):
    """Send payment success email to customer."""
    _send_email(
        subject=f'Payment Successful #{order.order_number} – OrganicMart',
        to_email=order.email or order.user.email,
        template_name='payment_success',
        context={'order': order},
    )


def send_shipping_email(order):
    """Send shipping notification email when order is dispatched."""
    _send_email(
        subject=f'Your Order #{order.order_number} Has Been Shipped – OrganicMart',
        to_email=order.email or order.user.email,
        template_name='shipping_notification',
        context={'order': order},
    )


def send_delivery_email(order):
    """Send delivery notification email when order is delivered."""
    _send_email(
        subject=f'Order #{order.order_number} Delivered – OrganicMart',
        to_email=order.email or order.user.email,
        template_name='delivery_notification',
        context={'order': order},
    )
