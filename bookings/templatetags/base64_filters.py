from django import template
import base64

register = template.Library()

@register.filter
def to_base64(value):
    """Convert binary data to base64 string"""
    if value:
        return base64.b64encode(value).decode('utf-8')
    return ''

@register.filter
def get_image_data(category):
    """Get image data as base64 string"""
    if category.image_data:
        return f"data:{category.image_type};base64,{base64.b64encode(category.image_data).decode('utf-8')}"
    return ''