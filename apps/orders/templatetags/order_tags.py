"""
Custom template tags and filters for the Orders app.
Usage: {% load order_tags %}
"""
from django import template

register = template.Library()


@register.filter(name='split')
def split_filter(value, delimiter=','):
    """Split a string by delimiter. Usage: {{ "a,b,c"|split:"," }}"""
    if not value:
        return []
    return value.split(delimiter)


@register.filter(name='cut')
def cut_filter(value, arg):
    """Remove all occurrences of arg from the string."""
    return value.replace(arg, ' ')


@register.filter(name='status_badge_class')
def status_badge_class(status):
    """Return the Bootstrap badge class for an order status."""
    mapping = {
        'PENDING': 'bg-warning text-dark',
        'CONFIRMED': 'bg-info text-dark',
        'PACKED': 'bg-primary',
        'SHIPPED': 'bg-secondary',
        'OUT_FOR_DELIVERY': 'bg-dark',
        'DELIVERED': 'bg-success',
        'CANCELLED': 'bg-danger',
        'RETURNED': 'bg-dark',
    }
    return mapping.get(status, 'bg-secondary')
