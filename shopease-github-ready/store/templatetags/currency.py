from decimal import Decimal, InvalidOperation

from django import template


register = template.Library()


def indian_grouping(number_text):
    """Format a whole number using Indian comma grouping."""
    sign = ""
    if number_text.startswith("-"):
        sign = "-"
        number_text = number_text[1:]

    if len(number_text) <= 3:
        return f"{sign}{number_text}"

    last_three = number_text[-3:]
    remaining = number_text[:-3]
    groups = []

    while len(remaining) > 2:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]

    if remaining:
        groups.insert(0, remaining)

    return f"{sign}{','.join(groups + [last_three])}"


@register.filter
def inr(value):
    """Display money in Indian rupees with Indian number grouping."""
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        return value

    if amount == amount.to_integral_value():
        return f"₹{indian_grouping(str(int(amount)))}"

    whole, decimal = f"{amount:.2f}".split(".")
    return f"₹{indian_grouping(whole)}.{decimal}"
