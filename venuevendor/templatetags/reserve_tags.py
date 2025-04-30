from django import template

register = template.Library()

@register.filter
def get_item(requests, item):
    for r in requests:
        if r.reservation and r.reservation.item == item:
            return r
    return None
