from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .cart import Cart
from .forms import CheckoutForm, LoginForm, OrderStatusForm, ProductForm, RegisterForm
from .models import Category, Order, OrderItem, Product


def safe_redirect_url(request, fallback):
    """Use a posted next URL only when it points back to this site."""
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return fallback


def staff_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return HttpResponseForbidden("Admin access is required.")
        return view_func(request, *args, **kwargs)

    return wrapper


def home(request):
    query = request.GET.get("q", "").strip()
    selected_category_slug = request.GET.get("category", "").strip()

    products = Product.objects.select_related("category").order_by("-is_featured", "-created_at")
    categories = Category.objects.all()
    selected_category = None

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

    if selected_category_slug:
        selected_category = get_object_or_404(Category, slug=selected_category_slug)
        products = products.filter(category=selected_category)

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "store/home.html",
        {
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "categories": categories,
            "query": query,
            "selected_category": selected_category,
            "selected_category_slug": selected_category_slug,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    related_products = Product.objects.select_related("category").filter(
        category=product.category
    ).exclude(id=product.id)[:4]

    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "related_products": related_products,
        },
    )


def cart_detail(request):
    return render(request, "store/cart.html")


@require_POST
def add_to_cart(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    fallback = product.get_absolute_url()

    try:
        quantity = int(request.POST.get("quantity", 1))
        cart.add(product=product, quantity=quantity)
        messages.success(request, f"{product.name} was added to your cart.")
    except (TypeError, ValueError) as exc:
        messages.error(request, str(exc))

    return redirect(safe_redirect_url(request, fallback))


@require_POST
def update_cart(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    try:
        quantity = int(request.POST.get("quantity", 1))
        if quantity <= 0:
            cart.remove(product)
            messages.info(request, f"{product.name} was removed from your cart.")
        else:
            cart.add(product=product, quantity=quantity, override_quantity=True)
            messages.success(request, "Cart updated.")
    except (TypeError, ValueError) as exc:
        messages.error(request, str(exc))

    return redirect("cart_detail")


@require_POST
def remove_from_cart(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f"{product.name} was removed from your cart.")
    return redirect("cart_detail")


@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty. Add products before checkout.")
        return redirect("cart_detail")

    initial_data = {
        "full_name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
    }
    form = CheckoutForm(request.POST or None, initial=initial_data)

    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.total_amount = Decimal("0.00")
                order.save()

                total_amount = Decimal("0.00")

                for cart_item in cart:
                    product = Product.objects.select_for_update().get(pk=cart_item["product"].pk)
                    quantity = cart_item["quantity"]

                    if quantity > product.stock:
                        raise ValueError(
                            f"{product.name} has only {product.stock} item(s) left in stock."
                        )

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.price,
                        quantity=quantity,
                    )

                    total_amount += product.price * quantity
                    product.stock -= quantity
                    product.save(update_fields=["stock"])

                order.total_amount = total_amount
                order.save(update_fields=["total_amount"])

        except Product.DoesNotExist:
            form.add_error(None, "A product in your cart is no longer available.")
        except ValueError as exc:
            form.add_error(None, str(exc))
        else:
            cart.clear()
            messages.success(request, "Your order was placed successfully.")
            return redirect("order_success", order_id=order.id)

    return render(request, "store/checkout.html", {"form": form})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        id=order_id,
        user=request.user,
    )
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/order_history.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    orders = Order.objects.prefetch_related("items", "items__product").select_related("user")
    if not request.user.is_staff:
        orders = orders.filter(user=request.user)

    order = get_object_or_404(orders, id=order_id)
    return render(request, "store/order_detail.html", {"order": order})


@staff_required
def staff_dashboard(request):
    stats = {
        "products": Product.objects.count(),
        "orders": Order.objects.count(),
        "users": Order.objects.values("user").distinct().count(),
        "revenue": Order.objects.exclude(status=Order.STATUS_CANCELLED).aggregate(
            total=Sum("total_amount")
        )["total"]
        or Decimal("0.00"),
    }
    recent_orders = Order.objects.select_related("user").prefetch_related("items")[:6]
    low_stock_products = Product.objects.select_related("category").filter(stock__lte=10).order_by("stock")[:6]
    status_counts = Order.objects.values("status").annotate(count=Count("id")).order_by("status")

    return render(
        request,
        "store/staff_dashboard.html",
        {
            "stats": stats,
            "recent_orders": recent_orders,
            "low_stock_products": low_stock_products,
            "status_counts": status_counts,
        },
    )


@staff_required
def manage_products(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.select_related("category").order_by("-updated_at")
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(brand__icontains=query) | Q(category__name__icontains=query)
        )

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "store/manage_products.html",
        {
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "query": query,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"{product.name} was created.")
        return redirect("manage_products")

    return render(request, "store/product_form.html", {"form": form, "title": "Add product"})


@staff_required
@require_http_methods(["GET", "POST"])
def product_update(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"{product.name} was updated.")
        return redirect("manage_products")

    return render(
        request,
        "store/product_form.html",
        {
            "form": form,
            "product": product,
            "title": "Edit product",
        },
    )


@staff_required
@require_POST
def product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product_name = product.name
    product.delete()
    messages.info(request, f"{product_name} was deleted.")
    return redirect("manage_products")


@staff_required
def manage_orders(request):
    status = request.GET.get("status", "").strip()
    orders = Order.objects.select_related("user").prefetch_related("items").order_by("-created_at")
    if status:
        orders = orders.filter(status=status)

    paginator = Paginator(orders, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "store/manage_orders.html",
        {
            "page_obj": page_obj,
            "orders": page_obj.object_list,
            "status": status,
            "status_choices": Order.STATUS_CHOICES,
        },
    )


@staff_required
@require_POST
def order_status_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    form = OrderStatusForm(request.POST, instance=order)
    if form.is_valid():
        form.save()
        messages.success(request, f"Order #{order.id} status updated to {order.get_status_display()}.")
    else:
        messages.error(request, "Order status could not be updated.")

    return redirect(safe_redirect_url(request, reverse("manage_orders")))


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to ShopEase. Your account is ready.")
        return redirect(safe_redirect_url(request, reverse("home")))

    return render(request, "store/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, "You are now logged in.")
        return redirect(safe_redirect_url(request, reverse("home")))

    return render(request, "store/login.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")
