from .cart import Cart


def cart_context(request):
    """Make cart data available in every template."""
    cart = Cart(request)
    return {
        "cart": cart,
        "cart_count": len(cart),
    }
