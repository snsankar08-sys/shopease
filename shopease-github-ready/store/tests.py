import json
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .management.commands.seed_products import MARKETPLACE_PRODUCTS
from .models import Category, Order, Product


@override_settings(ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"])
class StoreFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Test Category")
        self.product = Product.objects.create(
            name="Test Product",
            description="A product used for checking the main shopping flow.",
            price=Decimal("999.00"),
            stock=5,
            category=self.category,
        )
        self.user = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="strong-test-password",
        )
        self.staff_user = User.objects.create_user(
            username="manager",
            email="manager@example.com",
            password="strong-test-password",
            is_staff=True,
        )

    def test_home_lists_products(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Product")
        self.assertContains(response, "Test Category")

    def test_cart_add_update_and_remove(self):
        add_response = self.client.post(
            reverse("add_to_cart", args=[self.product.id]),
            {"quantity": "2", "next": reverse("cart_detail")},
            follow=True,
        )

        self.assertContains(add_response, "Test Product")
        self.assertContains(add_response, "\u20b91,998")

        update_response = self.client.post(
            reverse("update_cart", args=[self.product.id]),
            {"quantity": "3"},
            follow=True,
        )

        self.assertContains(update_response, "\u20b92,997")

        remove_response = self.client.post(
            reverse("remove_from_cart", args=[self.product.id]),
            follow=True,
        )

        self.assertContains(remove_response, "Your cart is empty")

    def test_checkout_requires_login(self):
        response = self.client.get(reverse("checkout"))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('checkout')}")

    def test_checkout_creates_order_and_reduces_stock(self):
        self.client.login(username="customer", password="strong-test-password")
        self.client.post(
            reverse("add_to_cart", args=[self.product.id]),
            {"quantity": "2"},
        )

        response = self.client.post(
            reverse("checkout"),
            {
                "full_name": "Test Customer",
                "email": "customer@example.com",
                "phone": "+1 555 0100",
                "address": "123 Test Street",
                "city": "Test City",
                "postal_code": "12345",
            },
            follow=True,
        )

        self.assertContains(response, "Order placed successfully")

        order = Order.objects.get()
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total_amount, Decimal("1998.00"))

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_product_api_allows_public_read_and_blocks_user_write(self):
        list_response = self.client.get(reverse("api_products"))

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.json()["count"], 1)

        self.client.login(username="customer", password="strong-test-password")
        create_response = self.client.post(
            reverse("api_products"),
            data=json.dumps(
                {
                    "name": "API Product",
                    "description": "Created from the product management API.",
                    "price": "1499.00",
                    "stock": 10,
                    "category": "API Category",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(create_response.status_code, 403)

    def test_staff_can_create_product_through_api(self):
        self.client.login(username="manager", password="strong-test-password")
        response = self.client.post(
            reverse("api_products"),
            data=json.dumps(
                {
                    "name": "API Product",
                    "brand": "ShopEase",
                    "description": "Created from the product management API.",
                    "price": "1499.00",
                    "original_price": "1999.00",
                    "stock": 10,
                    "rating": "4.4",
                    "review_count": 12,
                    "delivery_label": "Free delivery",
                    "category": "API Category",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.filter(name="API Product").count(), 1)

    def test_staff_can_track_and_update_order_status_through_api(self):
        order = Order.objects.create(
            user=self.user,
            full_name="Test Customer",
            email="customer@example.com",
            phone="+1 555 0100",
            address="123 Test Street",
            city="Test City",
            postal_code="12345",
            total_amount=Decimal("999.00"),
        )

        self.client.login(username="customer", password="strong-test-password")
        detail_response = self.client.get(reverse("api_order_detail", args=[order.id]))

        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.json()["status"], Order.STATUS_PENDING)

        self.client.logout()
        self.client.login(username="manager", password="strong-test-password")
        update_response = self.client.patch(
            reverse("api_order_detail", args=[order.id]),
            data=json.dumps({"status": Order.STATUS_SHIPPED}),
            content_type="application/json",
        )

        self.assertEqual(update_response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.STATUS_SHIPPED)

    def test_login_accepts_email_and_simple_password_registration(self):
        register_response = self.client.post(
            reverse("register"),
            {
                "username": "newcustomer",
                "first_name": "New",
                "last_name": "Customer",
                "email": "newcustomer@example.com",
                "password1": "demo123",
                "password2": "demo123",
            },
            follow=True,
        )

        self.assertEqual(register_response.status_code, 200)
        self.assertTrue(User.objects.filter(username="newcustomer").exists())

        self.client.logout()
        login_response = self.client.post(
            reverse("login"),
            {
                "username": "newcustomer@example.com",
                "password": "demo123",
            },
            follow=True,
        )

        self.assertContains(login_response, "You are now logged in.")

    def test_seed_catalog_has_at_least_100_products(self):
        self.assertGreaterEqual(len(MARKETPLACE_PRODUCTS), 100)

    def test_staff_dashboard_routes_are_role_protected(self):
        self.client.login(username="customer", password="strong-test-password")
        forbidden_response = self.client.get(reverse("staff_dashboard"))
        self.assertEqual(forbidden_response.status_code, 403)

        self.client.logout()
        self.client.login(username="manager", password="strong-test-password")

        dashboard_response = self.client.get(reverse("staff_dashboard"))
        products_response = self.client.get(reverse("manage_products"))
        orders_response = self.client.get(reverse("manage_orders"))

        self.assertContains(dashboard_response, "Store dashboard")
        self.assertContains(products_response, "Product management")
        self.assertContains(orders_response, "Order management")
