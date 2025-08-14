from django import template
import re
from unidecode import unidecode

register = template.Library()

@register.filter
def urlify(value):
    if not value:
        return ''

    value = unidecode(value)
    # replace spaces/dots with hyphens
    slug = re.sub(r"[ .]+", "-", value.strip())
    slug = re.sub(r"[^A-Za-z0-9\-]", "", slug)
    slug = slug.strip('-')
    return slug
