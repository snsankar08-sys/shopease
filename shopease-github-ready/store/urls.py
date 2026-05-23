from django.urls import path

from . import api
from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("products/<slug:slug>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:product_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.order_history, name="order_history"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("orders/success/<int:order_id>/", views.order_success, name="order_success"),
    path("dashboard/", views.staff_dashboard, name="staff_dashboard"),
    path("dashboard/products/", views.manage_products, name="manage_products"),
    path("dashboard/products/add/", views.product_create, name="product_create"),
    path("dashboard/products/<int:product_id>/edit/", views.product_update, name="product_update"),
    path("dashboard/products/<int:product_id>/delete/", views.product_delete, name="product_delete"),
    path("dashboard/orders/", views.manage_orders, name="manage_orders"),
    path("dashboard/orders/<int:order_id>/status/", views.order_status_update, name="order_status_update"),
    path("api/products/", api.api_products, name="api_products"),
    path("api/products/<int:product_id>/", api.api_product_detail, name="api_product_detail"),
    path("api/orders/", api.api_orders, name="api_orders"),
    path("api/orders/<int:order_id>/", api.api_order_detail, name="api_order_detail"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
]
