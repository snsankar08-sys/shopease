from django.contrib import admin

from .models import Category, Order, OrderItem, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "brand",
        "category",
        "price",
        "original_price",
        "rating",
        "stock",
        "is_featured",
        "created_at",
    ]
    list_filter = ["category", "created_at"]
    list_editable = ["price", "original_price", "rating", "stock", "is_featured"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "brand", "description"]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ["product", "product_name", "price", "quantity", "get_total"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "full_name", "status", "total_amount", "created_at"]
    list_filter = ["status", "created_at"]
    list_editable = ["status"]
    search_fields = ["user__username", "full_name", "email", "phone"]
    inlines = [OrderItemInline]
    readonly_fields = [
        "user",
        "full_name",
        "email",
        "phone",
        "address",
        "city",
        "postal_code",
        "total_amount",
        "created_at",
        "updated_at",
    ]
