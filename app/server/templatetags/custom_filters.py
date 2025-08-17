from django import template

register = template.Library()

@register.filter
def mul(value, arg):
    """Multiply value by arg"""
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return ''


@register.filter
def indian_comma(value):
    """
    Format numbers according to Indian numbering system
    Example: 1000 -> 1,000 ; 100000 -> 1,00,000
    """
    try:
        value = int(value)
    except (ValueError, TypeError):
        return value

    s = str(value)
    # Last 3 digits alag karo
    last_three = s[-3:]
    rest = s[:-3]

    if rest != '':
        # Har 2 digit pe comma lagao
        rest = list(rest)
        parts = []
        while len(rest) > 2:
            parts.insert(0, ''.join(rest[-2:]))
            rest = rest[:-2]
        if rest:
            parts.insert(0, ''.join(rest))
        formatted = ','.join(parts) + ',' + last_three
    else:
        formatted = last_three

    return formatted
