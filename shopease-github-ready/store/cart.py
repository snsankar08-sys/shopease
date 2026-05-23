from decimal import Decimal

from .models import Product


class Cart:
    """Session-backed shopping cart.

    The cart stores only product IDs and quantities in the session. Prices are
    read from the database so totals always use the latest product price.
    """

    SESSION_KEY = "cart"

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(self.SESSION_KEY)
        if cart is None:
            cart = self.session[self.SESSION_KEY] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):
        quantity = int(quantity)
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")

        product_id = str(product.id)
        current_quantity = int(self.cart.get(product_id, 0))
        new_quantity = quantity if override_quantity else current_quantity + quantity

        if new_quantity > product.stock:
            raise ValueError(f"Only {product.stock} item(s) available for {product.name}.")

        self.cart[product_id] = new_quantity
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids).select_related("category")
        product_map = {str(product.id): product for product in products}

        for product_id, quantity in self.cart.items():
            product = product_map.get(product_id)
            if product is None:
                continue

            item = {
                "product": product,
                "quantity": int(quantity),
                "total_price": product.price * int(quantity),
            }
            yield item

    def __len__(self):
        return sum(int(quantity) for quantity in self.cart.values())

    def get_total_price(self):
        total = Decimal("0.00")
        for item in self:
            total += item["total_price"]
        return total

    def clear(self):
        if self.SESSION_KEY in self.session:
            del self.session[self.SESSION_KEY]
            self.save()
