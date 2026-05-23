import json
from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods

from .models import Category, Order, Product


def json_error(message, status=400, errors=None):
    payload = {"error": message}
    if errors:
        payload["errors"] = errors
    return JsonResponse(payload, status=status)


def parse_json_body(request):
    if not request.body:
        return {}

    try:
        return json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return None


def require_staff_api(request):
    if not request.user.is_authenticated:
        return json_error("Authentication required.", status=401)
    if not request.user.is_staff:
        return json_error("Admin access required.", status=403)
    return None


def decimal_or_none(value):
    if value in (None, ""):
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Enter a valid decimal value.")


def product_to_dict(product, request=None):
    image_url = ""
    if product.image:
        image_url = product.image.url
        if request:
            image_url = request.build_absolute_uri(image_url)

    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "brand": product.brand,
        "description": product.description,
        "price": str(product.price),
        "original_price": str(product.original_price) if product.original_price else None,
        "discount_percent": product.discount_percent,
        "image_url": image_url,
        "stock": product.stock,
        "rating": str(product.rating),
        "review_count": product.review_count,
        "delivery_label": product.delivery_label,
        "is_featured": product.is_featured,
        "category": {
            "id": product.category.id,
            "name": product.category.name,
            "slug": product.category.slug,
        }
        if product.category
        else None,
        "created_at": product.created_at.isoformat(),
        "updated_at": product.updated_at.isoformat(),
    }


def order_to_dict(order):
    return {
        "id": order.id,
        "user": {
            "id": order.user.id,
            "username": order.user.username,
            "email": order.user.email,
        },
        "customer": {
            "full_name": order.full_name,
            "email": order.email,
            "phone": order.phone,
            "address": order.address,
            "city": order.city,
            "postal_code": order.postal_code,
        },
        "status": order.status,
        "status_display": order.get_status_display(),
        "total_amount": str(order.total_amount),
        "total_items": order.get_total_items(),
        "created_at": order.created_at.isoformat(),
        "updated_at": order.updated_at.isoformat(),
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product_name,
                "price": str(item.price),
                "quantity": item.quantity,
                "total": str(item.get_total()),
            }
            for item in order.items.all()
        ],
    }


def apply_product_payload(product, data):
    simple_fields = [
        "name",
        "brand",
        "description",
        "stock",
        "review_count",
        "delivery_label",
        "is_featured",
    ]

    for field in simple_fields:
        if field in data:
            setattr(product, field, data[field])

    if "price" in data:
        product.price = decimal_or_none(data["price"])
    if "original_price" in data:
        product.original_price = decimal_or_none(data["original_price"])
    if "rating" in data:
        product.rating = decimal_or_none(data["rating"])

    category = None
    if data.get("category_id"):
        category = get_object_or_404(Category, id=data["category_id"])
    elif data.get("category"):
        category, _ = Category.objects.get_or_create(name=data["category"])
    elif "category" in data and not data["category"]:
        category = None

    if "category_id" in data or "category" in data:
        product.category = category

    product.full_clean()
    product.save()
    return product


@require_http_methods(["GET", "POST"])
def api_products(request):
    if request.method == "GET":
        query = request.GET.get("q", "").strip()
        category_slug = request.GET.get("category", "").strip()
        products = Product.objects.select_related("category").order_by("-is_featured", "-created_at")

        if query:
            products = products.filter(name__icontains=query)
        if category_slug:
            products = products.filter(category__slug=category_slug)

        return JsonResponse(
            {
                "count": products.count(),
                "products": [product_to_dict(product, request) for product in products[:100]],
            }
        )

    staff_error = require_staff_api(request)
    if staff_error:
        return staff_error

    data = parse_json_body(request)
    if data is None:
        return json_error("Invalid JSON body.")

    try:
        product = apply_product_payload(Product(), data)
    except Exception as exc:
        return json_error("Product could not be created.", errors=str(exc))

    return JsonResponse(product_to_dict(product, request), status=201)


@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def api_product_detail(request, product_id):
    product = get_object_or_404(Product.objects.select_related("category"), id=product_id)

    if request.method == "GET":
        return JsonResponse(product_to_dict(product, request))

    staff_error = require_staff_api(request)
    if staff_error:
        return staff_error

    if request.method == "DELETE":
        product.delete()
        return JsonResponse({"message": "Product deleted."})

    data = parse_json_body(request)
    if data is None:
        return json_error("Invalid JSON body.")

    try:
        product = apply_product_payload(product, data)
    except Exception as exc:
        return json_error("Product could not be updated.", errors=str(exc))

    return JsonResponse(product_to_dict(product, request))


@require_http_methods(["GET"])
def api_orders(request):
    if not request.user.is_authenticated:
        return json_error("Authentication required.", status=401)

    orders = Order.objects.prefetch_related("items", "items__product").select_related("user")
    if not request.user.is_staff:
        orders = orders.filter(user=request.user)

    return JsonResponse(
        {
            "count": orders.count(),
            "orders": [order_to_dict(order) for order in orders[:100]],
        }
    )


@require_http_methods(["GET", "PUT", "PATCH"])
def api_order_detail(request, order_id):
    if not request.user.is_authenticated:
        return json_error("Authentication required.", status=401)

    orders = Order.objects.prefetch_related("items", "items__product").select_related("user")
    if not request.user.is_staff:
        orders = orders.filter(user=request.user)

    order = get_object_or_404(orders, id=order_id)

    if request.method == "GET":
        return JsonResponse(order_to_dict(order))

    staff_error = require_staff_api(request)
    if staff_error:
        return staff_error

    data = parse_json_body(request)
    if data is None:
        return json_error("Invalid JSON body.")

    status = data.get("status")
    valid_statuses = {choice[0] for choice in Order.STATUS_CHOICES}
    if status not in valid_statuses:
        return json_error("Invalid order status.", errors={"allowed_statuses": sorted(valid_statuses)})

    order.status = status
    order.save(update_fields=["status", "updated_at"])
    return JsonResponse(order_to_dict(order))
