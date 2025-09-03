from django import template
from catalogo.models import Book

register = template.Library()

@register.filter
def get_by_id(books, book_id):
    try:
        return books.get(id=book_id)
    except Book.DoesNotExist:
        return None

@register.filter
def mul(value, arg):
    return float(value) * float(arg)

@register.filter
def dict_get(d, key):
    return d.get(str(key)) or d.get(key) or 0

@register.filter
def sum(values):
    try:
        return sum(int(v) for v in values)
    except Exception:
        return 0