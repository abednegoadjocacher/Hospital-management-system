from django import template  # type: ignore

register = template.Library()

@register.filter
def status_color(status):
    if status == 'pending':
        return 'status-pending'
    elif status == 'confirmed':
        return 'status-confirmed'
    elif status == 'completed':
        return 'status-completed'
    elif status == 'cancelled':
        return 'status-cancelled'
    return ''
