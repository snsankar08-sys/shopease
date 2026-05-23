from decimal import Decimal
from html import escape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Category, Product


class Command(BaseCommand):
    help = "Create a real-world marketplace demo catalog for ShopEase."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fresh",
            action="store_true",
            help="Remove existing products and categories before adding the marketplace demo catalog.",
        )

    def handle(self, *args, **options):
        self.image_cache = {}

        if options["fresh"]:
            for product in Product.objects.exclude(image=""):
                product.image.delete(save=False)
            Product.objects.all().delete()
            Category.objects.all().delete()

        for item in MARKETPLACE_PRODUCTS:
            category, _ = Category.objects.get_or_create(name=item["category"])
            product, _ = Product.objects.update_or_create(
                name=item["name"],
                defaults={
                    "brand": item["brand"],
                    "description": item["description"],
                    "price": item["price"],
                    "original_price": item["original_price"],
                    "stock": item["stock"],
                    "rating": item["rating"],
                    "review_count": item["review_count"],
                    "delivery_label": item["delivery_label"],
                    "is_featured": item["is_featured"],
                    "category": category,
                },
            )

            if product.image:
                product.image.delete(save=False)

            content, filename = self.get_product_image(item)
            product.image.save(filename, content, save=True)

        self.stdout.write(self.style.SUCCESS("Real-world ShopEase marketplace products are ready."))

    def get_product_image(self, item):
        try:
            url = item["image_url"]
            if url not in self.image_cache:
                self.image_cache[url] = self.download_image(url)
            image_bytes, extension = self.image_cache[url]
            filename = f"{slugify(item['name'])}{extension}"
            return ContentFile(image_bytes), filename
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            self.stdout.write(
                self.style.WARNING(
                    f"Could not download image for {item['name']}. Using local fallback. {exc}"
                )
            )
            svg = self.build_fallback_svg(item)
            filename = f"{slugify(item['name'])}.svg"
            return ContentFile(svg.encode("utf-8")), filename

    @staticmethod
    def download_image(url):
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=25) as response:
            content_type = response.headers.get_content_type()
            image_bytes = response.read()

        if "png" in content_type:
            extension = ".png"
        elif "webp" in content_type:
            extension = ".webp"
        else:
            extension = ".jpg"

        return image_bytes, extension

    @staticmethod
    def build_fallback_svg(item):
        name = escape(item["name"])
        category = escape(item["category"])
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="650" viewBox="0 0 900 650">
  <rect width="900" height="650" rx="30" fill="#f4f7fb"/>
  <rect x="135" y="88" width="630" height="390" rx="36" fill="#ffffff"/>
  <circle cx="450" cy="280" r="128" fill="#dbeafe"/>
  <path d="M355 340 H545" stroke="#2563eb" stroke-width="22" stroke-linecap="round"/>
  <path d="M385 282 H515" stroke="#f97316" stroke-width="18" stroke-linecap="round"/>
  <rect x="74" y="520" width="752" height="84" rx="22" fill="#111827"/>
  <text x="108" y="556" font-family="Arial, sans-serif" font-size="32" font-weight="800" fill="#ffffff">{name}</text>
  <text x="108" y="586" font-family="Arial, sans-serif" font-size="20" font-weight="700" fill="#93c5fd">{category}</text>
</svg>"""


MARKETPLACE_PRODUCTS = [
    {
        "category": "Mobiles",
        "brand": "Apple",
        "name": "Apple iPhone 15 128GB",
        "description": "A premium 5G smartphone with a bright OLED display, powerful camera system, and all-day battery life.",
        "price": Decimal("68999.00"),
        "original_price": Decimal("79900.00"),
        "stock": 18,
        "rating": Decimal("4.6"),
        "review_count": 4285,
        "delivery_label": "Free delivery by tomorrow",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Mobiles",
        "brand": "Samsung",
        "name": "Samsung Galaxy S24 5G",
        "description": "Flagship Android phone with smooth display, pro-grade cameras, and fast performance for daily multitasking.",
        "price": Decimal("59999.00"),
        "original_price": Decimal("74999.00"),
        "stock": 14,
        "rating": Decimal("4.5"),
        "review_count": 3120,
        "delivery_label": "Free express delivery",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1598327105666-5b89351aff97?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Computers",
        "brand": "Dell",
        "name": "Dell Inspiron 15 Laptop",
        "description": "Everyday laptop with a 15.6 inch display, SSD storage, and reliable performance for work and study.",
        "price": Decimal("52990.00"),
        "original_price": Decimal("65990.00"),
        "stock": 11,
        "rating": Decimal("4.3"),
        "review_count": 1674,
        "delivery_label": "Free delivery in 2 days",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Audio",
        "brand": "Sony",
        "name": "Sony Noise Cancelling Headphones",
        "description": "Wireless over-ear headphones with active noise cancellation, clear calls, and premium comfort.",
        "price": Decimal("29990.00"),
        "original_price": Decimal("34990.00"),
        "stock": 19,
        "rating": Decimal("4.7"),
        "review_count": 5920,
        "delivery_label": "Free delivery by tomorrow",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Wearables",
        "brand": "Apple",
        "name": "Apple Watch Series 9",
        "description": "Smart watch with fitness tracking, notifications, health insights, and a bright always-on display.",
        "price": Decimal("41900.00"),
        "original_price": Decimal("45900.00"),
        "stock": 16,
        "rating": Decimal("4.6"),
        "review_count": 2385,
        "delivery_label": "Free express delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Audio",
        "brand": "JBL",
        "name": "JBL Flip Bluetooth Speaker",
        "description": "Portable waterproof Bluetooth speaker with punchy sound, durable build, and long playback time.",
        "price": Decimal("8999.00"),
        "original_price": Decimal("11999.00"),
        "stock": 24,
        "rating": Decimal("4.4"),
        "review_count": 7210,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Computers",
        "brand": "Logitech",
        "name": "Logitech Mechanical Keyboard",
        "description": "Backlit mechanical keyboard with tactile keys, sturdy frame, and fast response for work or gaming.",
        "price": Decimal("5995.00"),
        "original_price": Decimal("8995.00"),
        "stock": 30,
        "rating": Decimal("4.4"),
        "review_count": 1186,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Cameras",
        "brand": "Canon",
        "name": "Canon EOS Mirrorless Camera",
        "description": "Compact mirrorless camera for sharp photos, 4K-style video, and beginner-friendly creative shooting.",
        "price": Decimal("54990.00"),
        "original_price": Decimal("67990.00"),
        "stock": 8,
        "rating": Decimal("4.5"),
        "review_count": 932,
        "delivery_label": "Free delivery in 2 days",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Fashion",
        "brand": "Nike",
        "name": "Nike Revolution Running Shoes",
        "description": "Lightweight running shoes with cushioned support for walking, training, and everyday comfort.",
        "price": Decimal("3495.00"),
        "original_price": Decimal("4995.00"),
        "stock": 42,
        "rating": Decimal("4.2"),
        "review_count": 8640,
        "delivery_label": "Free delivery",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Fashion",
        "brand": "Adidas",
        "name": "Adidas Training T-Shirt",
        "description": "Breathable training t-shirt with quick-dry fabric for workouts and casual daily wear.",
        "price": Decimal("999.00"),
        "original_price": Decimal("1799.00"),
        "stock": 60,
        "rating": Decimal("4.1"),
        "review_count": 4921,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Fashion",
        "brand": "Levi's",
        "name": "Levi's Denim Jacket",
        "description": "Classic denim jacket with a structured fit, button closure, and versatile all-season styling.",
        "price": Decimal("3299.00"),
        "original_price": Decimal("4999.00"),
        "stock": 21,
        "rating": Decimal("4.3"),
        "review_count": 2130,
        "delivery_label": "Free delivery in 2 days",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Fashion",
        "brand": "Ray-Ban",
        "name": "Ray-Ban Aviator Sunglasses",
        "description": "Timeless aviator sunglasses with a lightweight metal frame and UV-protective lenses.",
        "price": Decimal("6990.00"),
        "original_price": Decimal("8990.00"),
        "stock": 26,
        "rating": Decimal("4.4"),
        "review_count": 1748,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Bags",
        "brand": "Samsonite",
        "name": "Samsonite Travel Backpack",
        "description": "Durable travel backpack with laptop storage, organizer pockets, and padded shoulder straps.",
        "price": Decimal("2499.00"),
        "original_price": Decimal("3999.00"),
        "stock": 33,
        "rating": Decimal("4.3"),
        "review_count": 3586,
        "delivery_label": "Free delivery",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Beauty",
        "brand": "Lakme",
        "name": "Lakme Matte Lip Color",
        "description": "Smooth matte lip color with rich pigment, comfortable wear, and a compact travel-friendly tube.",
        "price": Decimal("499.00"),
        "original_price": Decimal("799.00"),
        "stock": 75,
        "rating": Decimal("4.2"),
        "review_count": 10420,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1586495777744-4413f21062fa?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Beauty",
        "brand": "Nivea",
        "name": "Nivea Body Lotion",
        "description": "Daily moisturizing body lotion for soft skin, quick absorption, and non-sticky comfort.",
        "price": Decimal("349.00"),
        "original_price": Decimal("499.00"),
        "stock": 80,
        "rating": Decimal("4.3"),
        "review_count": 11240,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1556228720-195a672e8a03?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Beauty",
        "brand": "Minimalist",
        "name": "Minimalist Vitamin C Face Serum",
        "description": "Lightweight vitamin C serum for daily skincare, brightening care, and smooth texture.",
        "price": Decimal("699.00"),
        "original_price": Decimal("999.00"),
        "stock": 54,
        "rating": Decimal("4.4"),
        "review_count": 6385,
        "delivery_label": "Free delivery",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Beauty",
        "brand": "Calvin Klein",
        "name": "Calvin Klein Eau de Parfum",
        "description": "Elegant fragrance with fresh top notes, a warm base, and a premium glass bottle.",
        "price": Decimal("3999.00"),
        "original_price": Decimal("5999.00"),
        "stock": 18,
        "rating": Decimal("4.5"),
        "review_count": 2190,
        "delivery_label": "Free delivery in 2 days",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1541643600914-78b084683601?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Home & Kitchen",
        "brand": "Instant Pot",
        "name": "Instant Pot Air Fryer",
        "description": "Compact air fryer for crispy snacks, quick dinners, and healthier cooking with less oil.",
        "price": Decimal("8999.00"),
        "original_price": Decimal("12999.00"),
        "stock": 13,
        "rating": Decimal("4.4"),
        "review_count": 2760,
        "delivery_label": "Free delivery in 2 days",
        "is_featured": True,
        "image_url": "https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Home & Kitchen",
        "brand": "Philips",
        "name": "Philips LED Desk Lamp",
        "description": "Adjustable LED desk lamp with soft light modes for study tables, work desks, and bedside use.",
        "price": Decimal("1299.00"),
        "original_price": Decimal("1999.00"),
        "stock": 44,
        "rating": Decimal("4.2"),
        "review_count": 3275,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Home & Kitchen",
        "brand": "Prestige",
        "name": "Prestige Electric Kettle",
        "description": "Fast-boil electric kettle with auto cut-off, stainless steel body, and easy-pour spout.",
        "price": Decimal("1499.00"),
        "original_price": Decimal("2499.00"),
        "stock": 37,
        "rating": Decimal("4.1"),
        "review_count": 5150,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Home & Kitchen",
        "brand": "IKEA",
        "name": "IKEA Ergonomic Office Chair",
        "description": "Comfortable office chair with adjustable height, supportive backrest, and smooth rolling wheels.",
        "price": Decimal("7990.00"),
        "original_price": Decimal("9990.00"),
        "stock": 12,
        "rating": Decimal("4.3"),
        "review_count": 1985,
        "delivery_label": "Free furniture delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Sports & Fitness",
        "brand": "Boldfit",
        "name": "Boldfit Yoga Mat",
        "description": "Anti-skid yoga mat with extra cushioning for home workouts, stretching, pilates, and yoga.",
        "price": Decimal("899.00"),
        "original_price": Decimal("1499.00"),
        "stock": 58,
        "rating": Decimal("4.2"),
        "review_count": 7440,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1592432678016-e910b452f9a2?auto=format&fit=crop&w=900&q=80",
    },
    {
        "category": "Sports & Fitness",
        "brand": "Milton",
        "name": "Milton Stainless Steel Bottle",
        "description": "Insulated stainless steel bottle for office, gym, school, and travel hydration.",
        "price": Decimal("599.00"),
        "original_price": Decimal("999.00"),
        "stock": 64,
        "rating": Decimal("4.3"),
        "review_count": 9060,
        "delivery_label": "Free delivery",
        "is_featured": False,
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=900&q=80",
    },
]


IMAGE_URLS = {
    "phone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=900&q=80",
    "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80",
    "audio": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80",
    "watch": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80",
    "speaker": "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=900&q=80",
    "keyboard": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=80",
    "camera": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=900&q=80",
    "shoes": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
    "fashion": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80",
    "jacket": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=900&q=80",
    "sunglasses": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=900&q=80",
    "bag": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=80",
    "beauty": "https://images.unsplash.com/photo-1586495777744-4413f21062fa?auto=format&fit=crop&w=900&q=80",
    "skincare": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?auto=format&fit=crop&w=900&q=80",
    "perfume": "https://images.unsplash.com/photo-1541643600914-78b084683601?auto=format&fit=crop&w=900&q=80",
    "kitchen": "https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=900&q=80",
    "lamp": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=80",
    "chair": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=900&q=80",
    "fitness": "https://images.unsplash.com/photo-1592432678016-e910b452f9a2?auto=format&fit=crop&w=900&q=80",
    "bottle": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=900&q=80",
    "grocery": "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=900&q=80",
    "cleaning": "https://images.unsplash.com/photo-1585421514738-01798e348b17?auto=format&fit=crop&w=900&q=80",
    "baby": "https://images.unsplash.com/photo-1515488042361-ee00e0ddd4e4?auto=format&fit=crop&w=900&q=80",
    "pet": "https://images.unsplash.com/photo-1560807707-8cc77767d783?auto=format&fit=crop&w=900&q=80",
    "office": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=900&q=80",
    "toy": "https://images.unsplash.com/photo-1566576912321-d58ddd7a6088?auto=format&fit=crop&w=900&q=80",
    "book": "https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&w=900&q=80",
    "auto": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=900&q=80",
}


def product_row(
    category,
    brand,
    name,
    description,
    price,
    original_price,
    stock,
    rating,
    review_count,
    image_key,
    is_featured=False,
    delivery_label="Free delivery",
):
    return {
        "category": category,
        "brand": brand,
        "name": name,
        "description": description,
        "price": Decimal(str(price)),
        "original_price": Decimal(str(original_price)),
        "stock": stock,
        "rating": Decimal(str(rating)),
        "review_count": review_count,
        "delivery_label": delivery_label,
        "is_featured": is_featured,
        "image_url": IMAGE_URLS[image_key],
    }


ESSENTIAL_PRODUCT_ROWS = [
    ("Mobiles", "Google", "Google Pixel 8a 128GB", "Compact 5G phone with a clean Android experience and excellent camera features.", 38999, 52999, 25, 4.4, 2840, "phone", True),
    ("Mobiles", "OnePlus", "OnePlus Nord CE 4 5G", "Fast everyday phone with smooth display, rapid charging, and strong battery backup.", 24999, 29999, 36, 4.3, 6240, "phone", True),
    ("Mobiles", "Redmi", "Redmi Note 13 Pro 5G", "Value-focused smartphone with high refresh display and reliable daily performance.", 21999, 27999, 42, 4.2, 8150, "phone"),
    ("Mobiles", "Motorola", "Motorola Edge 50 Fusion", "Slim Android phone with vibrant display, fast charging, and clean software.", 22999, 27999, 30, 4.3, 3560, "phone"),
    ("Mobiles", "Samsung", "Samsung Galaxy M35 5G", "Large battery smartphone for streaming, browsing, video calls, and daily use.", 19999, 24999, 44, 4.2, 9120, "phone"),
    ("Electronics", "Anker", "USB-C Fast Charger 33W", "Compact wall charger for phones, earbuds, tablets, and travel bags.", 899, 1499, 80, 4.4, 6400, "phone"),
    ("Electronics", "Mi", "20000mAh Power Bank", "High-capacity power bank with dual output for phones and accessories.", 1799, 2499, 55, 4.3, 12200, "bottle", True),
    ("Electronics", "Logitech", "Logitech Wireless Mouse", "Comfortable wireless mouse for office work, study, and daily browsing.", 799, 1299, 90, 4.4, 16400, "keyboard"),
    ("Electronics", "Belkin", "USB-C Multiport Hub", "Portable USB-C hub with HDMI, USB, and card reader for laptops and tablets.", 2499, 3999, 28, 4.2, 1850, "keyboard"),
    ("Electronics", "Wipro", "Smart LED Bulb 12W", "App-controlled LED bulb with warm and cool lighting modes.", 499, 899, 120, 4.1, 7200, "lamp"),
    ("Electronics", "TP-Link", "Dual Band Wi-Fi Router", "Stable dual-band router for work-from-home, streaming, and online classes.", 1999, 2999, 33, 4.3, 5400, "laptop"),
    ("Electronics", "SanDisk", "64GB Memory Card", "Reliable memory card for phones, cameras, dash cams, and tablets.", 499, 799, 110, 4.5, 21800, "camera"),
    ("Electronics", "Spigen", "Tempered Glass Screen Protector", "Scratch-resistant screen protector with easy installation kit.", 299, 699, 140, 4.2, 18500, "phone"),
    ("Electronics", "HP", "HD Webcam with Microphone", "HD webcam for meetings, online classes, interviews, and streaming.", 1799, 2999, 40, 4.1, 3210, "camera"),
    ("Computers", "HP", "HP 15s Ryzen Laptop", "15.6 inch laptop with SSD storage for students, office users, and home work.", 45990, 57990, 12, 4.2, 1560, "laptop", True),
    ("Computers", "Lenovo", "Lenovo IdeaPad Slim 3", "Slim laptop with dependable performance for productivity and learning.", 42990, 55990, 14, 4.2, 1840, "laptop"),
    ("Computers", "Apple", "MacBook Air M2", "Lightweight laptop with long battery life and excellent performance for creative work.", 89990, 99900, 8, 4.7, 3420, "laptop", True),
    ("Computers", "Acer", "Acer 24 Inch Full HD Monitor", "Full HD monitor for office desks, coding setups, and entertainment.", 8999, 12999, 24, 4.3, 2680, "laptop"),
    ("Computers", "Samsung", "Portable SSD 1TB", "Fast external SSD for backups, photos, videos, and project files.", 7499, 10999, 35, 4.6, 5980, "keyboard"),
    ("Home & Kitchen", "Prestige", "Stainless Steel Cookware Set", "Durable cookware set for daily cooking, boiling, sauteing, and meal prep.", 2499, 3999, 28, 4.3, 4450, "kitchen", True),
    ("Home & Kitchen", "Hawkins", "Pressure Cooker 5L", "Trusted pressure cooker for rice, dal, curries, and fast everyday cooking.", 2199, 2999, 34, 4.5, 9820, "kitchen"),
    ("Home & Kitchen", "Tefal", "Non-stick Frying Pan", "Non-stick pan for omelettes, stir fry, pancakes, and quick breakfasts.", 1099, 1899, 48, 4.2, 6240, "kitchen"),
    ("Home & Kitchen", "Bajaj", "Mixer Grinder 750W", "Powerful mixer grinder for chutneys, smoothies, masala, and kitchen prep.", 3499, 4999, 22, 4.3, 7450, "kitchen", True),
    ("Home & Kitchen", "Solimo", "Glass Storage Containers Set", "Microwave-safe food containers for leftovers, lunch, and pantry storage.", 899, 1499, 70, 4.2, 5100, "kitchen"),
    ("Home & Kitchen", "Corelle", "Dinner Set 24 Pieces", "Elegant dinnerware set for family meals and hosting guests.", 4499, 6999, 18, 4.4, 2180, "kitchen"),
    ("Home & Kitchen", "Kent", "Water Purifier", "Home water purifier for everyday drinking water and kitchen use.", 13999, 18999, 9, 4.3, 3020, "kitchen", True, "Free installation"),
    ("Home & Kitchen", "Milton", "Microwave Safe Lunch Box", "Leak-resistant lunch box set for school, office, and travel.", 599, 999, 95, 4.2, 11200, "kitchen"),
    ("Home & Kitchen", "Wakefit", "Memory Foam Pillow", "Supportive pillow for comfortable sleep and neck support.", 799, 1299, 60, 4.1, 6200, "chair"),
    ("Home & Kitchen", "Spaces", "Cotton Bath Towels Set", "Soft absorbent towel set for daily bath and guest use.", 999, 1699, 56, 4.2, 4800, "fashion"),
    ("Home & Kitchen", "Bombay Dyeing", "Queen Bedsheet Set", "Soft bedsheet set with pillow covers for everyday bedroom comfort.", 1199, 2199, 50, 4.1, 5600, "chair"),
    ("Home & Kitchen", "Nilkamal", "Compact Shoe Rack", "Space-saving shoe rack for entryways, bedrooms, and small apartments.", 1799, 2999, 26, 4.0, 2100, "chair"),
    ("Appliances", "LG", "Front Load Washing Machine", "Energy-efficient washing machine with multiple wash programs for family laundry.", 32990, 42990, 8, 4.4, 1880, "kitchen", True, "Free installation"),
    ("Appliances", "Samsung", "Double Door Refrigerator", "Spacious refrigerator with convertible storage and efficient cooling.", 34990, 45990, 7, 4.4, 2460, "kitchen", True, "Free delivery and installation"),
    ("Appliances", "Voltas", "1.5 Ton Split AC", "Cooling AC for bedrooms and living rooms with energy-saving operation.", 36990, 48990, 6, 4.3, 1760, "chair", True, "Free installation"),
    ("Appliances", "Eufy", "Robot Vacuum Cleaner", "Smart robot vacuum for automated daily floor cleaning.", 16999, 24999, 13, 4.2, 1450, "cleaning"),
    ("Appliances", "Philips", "Steam Iron", "Quick-heating steam iron for shirts, uniforms, sarees, and daily clothes.", 1499, 2499, 42, 4.2, 6820, "cleaning"),
    ("Appliances", "Havells", "Room Heater", "Compact room heater for winter comfort and small spaces.", 1899, 2999, 32, 4.1, 3020, "chair"),
    ("Appliances", "Crompton", "Ceiling Fan", "Energy-efficient ceiling fan with strong airflow and modern styling.", 1699, 2499, 46, 4.2, 7300, "chair"),
    ("Appliances", "Prestige", "Induction Cooktop", "Portable induction cooktop for quick cooking and small kitchens.", 2299, 3499, 38, 4.3, 8100, "kitchen"),
    ("Groceries", "India Gate", "Basmati Rice 5kg", "Long-grain basmati rice for biryani, pulao, fried rice, and daily meals.", 699, 899, 85, 4.4, 9200, "grocery", True),
    ("Groceries", "Aashirvaad", "Whole Wheat Atta 10kg", "Whole wheat flour for rotis, parathas, pooris, and everyday cooking.", 549, 699, 90, 4.5, 14800, "grocery"),
    ("Groceries", "Fortune", "Sunflower Oil 5L", "Cooking oil for frying, sauteing, and regular household cooking.", 799, 999, 78, 4.3, 8600, "grocery"),
    ("Groceries", "Madhur", "Sugar 5kg", "Everyday sugar pack for tea, coffee, sweets, and baking.", 299, 399, 100, 4.4, 5200, "grocery"),
    ("Groceries", "Tata Sampann", "Toor Dal 2kg", "Protein-rich dal for daily meals, sambar, and comfort food.", 349, 449, 88, 4.4, 7600, "grocery"),
    ("Groceries", "Tata Tea", "Tea Powder 1kg", "Strong everyday tea powder for morning and evening chai.", 449, 599, 84, 4.5, 13200, "grocery"),
    ("Groceries", "Nescafe", "Instant Coffee Jar", "Instant coffee jar for quick hot or cold coffee at home.", 299, 399, 76, 4.4, 9400, "grocery"),
    ("Groceries", "Kellogg's", "Breakfast Cereal", "Crunchy breakfast cereal for quick morning meals and snacks.", 349, 499, 70, 4.2, 4300, "grocery"),
    ("Groceries", "Pintola", "Peanut Butter", "Creamy peanut butter for toast, smoothies, and protein snacks.", 399, 599, 64, 4.3, 8600, "grocery"),
    ("Groceries", "Nutraj", "Mixed Dry Fruits 500g", "Mixed almonds, cashews, raisins, and pistachios for healthy snacking.", 599, 899, 58, 4.3, 3900, "grocery"),
    ("Household Essentials", "Vim", "Dishwash Liquid 2L", "Grease-cutting dishwash liquid for daily utensils and kitchen cleaning.", 299, 399, 110, 4.5, 15000, "cleaning"),
    ("Household Essentials", "Surf Excel", "Laundry Detergent 4kg", "Laundry detergent for bright clothes and effective stain removal.", 649, 899, 86, 4.5, 17600, "cleaning"),
    ("Household Essentials", "Harpic", "Toilet Cleaner Pack", "Toilet cleaning liquid for stain removal and fresh hygiene.", 249, 349, 120, 4.4, 13200, "cleaning"),
    ("Household Essentials", "Lizol", "Floor Cleaner 2L", "Disinfectant floor cleaner for regular home cleaning.", 399, 549, 94, 4.5, 11800, "cleaning"),
    ("Personal Care", "Dove", "Daily Shampoo", "Gentle shampoo for regular hair wash and soft, manageable hair.", 349, 499, 90, 4.4, 16400, "beauty"),
    ("Personal Care", "Colgate", "Toothpaste Family Pack", "Family toothpaste pack for daily oral care and fresh breath.", 299, 399, 130, 4.5, 19000, "beauty"),
    ("Personal Care", "Oral-B", "Electric Toothbrush", "Rechargeable toothbrush for deeper daily cleaning and gum care.", 1699, 2499, 35, 4.3, 5200, "beauty"),
    ("Personal Care", "Garnier", "Face Wash", "Daily face wash for oil control and fresh skin feel.", 199, 299, 100, 4.3, 11200, "skincare"),
    ("Personal Care", "Neutrogena", "Sunscreen SPF 50", "Lightweight sunscreen for daily sun protection.", 699, 999, 70, 4.4, 8200, "skincare", True),
    ("Personal Care", "Philips", "Hair Dryer", "Compact hair dryer with heat settings for quick styling.", 1299, 1999, 38, 4.2, 6100, "beauty"),
    ("Personal Care", "Mi", "Beard Trimmer", "Cordless trimmer with adjustable length settings for grooming.", 999, 1499, 58, 4.3, 13800, "beauty"),
    ("Personal Care", "Dettol", "Handwash Refill 1.5L", "Antibacterial handwash refill for kitchen and bathroom use.", 249, 349, 115, 4.5, 9600, "cleaning"),
    ("Health & Wellness", "HealthKart", "Multivitamin Tablets", "Daily multivitamin supplement for general wellness support.", 499, 799, 62, 4.2, 7100, "skincare"),
    ("Health & Wellness", "Omron", "Digital Thermometer", "Quick-read thermometer for home health monitoring.", 249, 399, 72, 4.3, 8400, "skincare"),
    ("Health & Wellness", "Dr Trust", "Blood Pressure Monitor", "Home blood pressure monitor with digital display and memory.", 1799, 2999, 28, 4.3, 4800, "skincare", True),
    ("Health & Wellness", "Apollo", "First Aid Kit", "Compact first aid kit for home, travel, office, and car use.", 399, 699, 54, 4.2, 3500, "skincare"),
    ("Health & Wellness", "MuscleBlaze", "Whey Protein Powder", "Protein supplement for workouts, recovery, and daily nutrition.", 2299, 3299, 32, 4.3, 6400, "fitness"),
    ("Health & Wellness", "Boldfit", "Resistance Bands Set", "Resistance bands for stretching, strength training, and home workouts.", 599, 999, 66, 4.2, 5700, "fitness"),
    ("Health & Wellness", "HealthSense", "Digital Weighing Scale", "Bathroom scale with digital display for weight tracking.", 899, 1499, 50, 4.3, 7600, "fitness"),
    ("Baby Care", "Pampers", "Baby Diapers Large Pack", "Soft baby diapers with overnight absorbency and comfortable fit.", 899, 1299, 74, 4.5, 18200, "baby", True),
    ("Baby Care", "Himalaya", "Baby Wipes Pack", "Gentle baby wipes for diaper changes, travel, and quick cleaning.", 249, 349, 100, 4.4, 9800, "baby"),
    ("Baby Care", "Johnson's", "Baby Lotion", "Mild moisturizing lotion for daily baby skincare.", 299, 449, 76, 4.4, 7200, "baby"),
    ("Baby Care", "Philips Avent", "Baby Feeding Bottle", "Easy-grip feeding bottle with anti-colic nipple design.", 599, 899, 46, 4.3, 4100, "baby"),
    ("Baby Care", "Sebamed", "Baby Shampoo", "Gentle shampoo formulated for baby's sensitive scalp.", 549, 799, 42, 4.4, 3600, "baby"),
    ("Baby Care", "LuvLap", "Baby Stroller", "Foldable baby stroller for walks, shopping, and travel.", 4999, 7999, 15, 4.2, 2300, "baby", True, "Free delivery in 2 days"),
    ("Pet Supplies", "Pedigree", "Dog Food 3kg", "Balanced dry dog food for daily nutrition and healthy growth.", 699, 899, 68, 4.4, 8400, "pet"),
    ("Pet Supplies", "Whiskas", "Cat Food 3kg", "Dry cat food with essential nutrients for adult cats.", 799, 999, 54, 4.4, 6100, "pet"),
    ("Pet Supplies", "Heads Up For Tails", "Pet Shampoo", "Gentle pet shampoo for clean coat and fresh smell.", 399, 599, 45, 4.2, 2400, "pet"),
    ("Pet Supplies", "Amazon Basics", "Dog Leash", "Durable dog leash for daily walks and basic training.", 299, 499, 80, 4.2, 4200, "pet"),
    ("Pet Supplies", "Goofy Tails", "Pet Bed", "Soft pet bed for dogs and cats to rest comfortably.", 1299, 1999, 26, 4.1, 1850, "pet"),
    ("Office & Study", "Classmate", "Notebook Pack of 6", "Ruled notebooks for school, college, office notes, and journaling.", 299, 399, 125, 4.5, 11400, "book"),
    ("Office & Study", "Cello", "Ball Pen Set", "Smooth writing ball pens for students and office users.", 149, 249, 160, 4.4, 8900, "office"),
    ("Office & Study", "Skybags", "School Backpack", "Spacious backpack with laptop sleeve and organizer pockets.", 1499, 2499, 44, 4.3, 5400, "bag"),
    ("Office & Study", "Amazon Basics", "Desk Organizer", "Compact desk organizer for stationery, notes, and accessories.", 499, 899, 48, 4.2, 2800, "office"),
    ("Office & Study", "Casio", "Scientific Calculator", "Scientific calculator for school, college, engineering, and exams.", 995, 1295, 40, 4.6, 9600, "office"),
    ("Office & Study", "JK Copier", "Printer Paper A4 Ream", "A4 printer paper for home, school, office, and assignments.", 399, 499, 90, 4.4, 7100, "office"),
    ("Toys & Games", "LEGO", "Building Blocks Toy Set", "Creative building block set for kids and family playtime.", 1499, 2499, 34, 4.6, 5500, "toy", True),
    ("Toys & Games", "Hot Wheels", "Remote Control Car", "Rechargeable remote control car for indoor and outdoor play.", 999, 1699, 38, 4.2, 4300, "toy"),
    ("Toys & Games", "Hasbro", "Family Board Game", "Fun board game for family nights, parties, and weekend play.", 699, 999, 46, 4.3, 3900, "toy"),
    ("Toys & Games", "Funskool", "Puzzle Set 500 Pieces", "Puzzle set for focus, creativity, and relaxing screen-free time.", 499, 799, 52, 4.2, 2600, "toy"),
    ("Toys & Games", "Faber-Castell", "Art & Craft Kit", "Colorful craft kit with pencils, crayons, and creative supplies.", 599, 999, 60, 4.4, 4800, "toy"),
    ("Automotive", "Bergmann", "Car Vacuum Cleaner", "Portable car vacuum cleaner for seats, mats, and dashboard cleaning.", 1499, 2499, 30, 4.1, 2200, "auto"),
    ("Automotive", "Vega", "Bike Helmet", "ISI-certified helmet with comfortable padding and clear visor.", 1299, 1999, 40, 4.3, 7600, "auto"),
    ("Automotive", "Portronics", "Car Phone Holder", "Adjustable phone holder for dashboard and windshield mounting.", 399, 699, 85, 4.2, 6200, "auto"),
    ("Automotive", "3M", "Microfiber Cleaning Cloths", "Reusable microfiber cloths for car, home, gadgets, and glass cleaning.", 249, 399, 110, 4.4, 9800, "cleaning"),
    ("Fashion", "Allen Solly", "Men's Formal Shirt", "Classic formal shirt for office, interviews, and smart casual outfits.", 999, 1899, 54, 4.2, 4600, "fashion"),
    ("Fashion", "Lavie", "Women's Handbag", "Everyday handbag with zip compartments and polished styling.", 1799, 2999, 30, 4.3, 3100, "bag"),
    ("Fashion", "Puma", "Casual Sneakers", "Comfortable sneakers for daily wear, travel, and weekend outings.", 2499, 3999, 48, 4.3, 6700, "shoes"),
    ("Fashion", "Jockey", "Sports Socks Pack", "Soft cotton blend socks for daily wear and workouts.", 399, 699, 100, 4.3, 8700, "fashion"),
    ("Fashion", "Fossil", "Analog Wrist Watch", "Classic wrist watch with durable strap and everyday styling.", 5495, 7995, 18, 4.4, 2100, "watch"),
    ("Fashion", "WildHorn", "Leather Wallet", "Slim leather wallet with card slots and cash compartment.", 599, 999, 72, 4.3, 7400, "fashion"),
]


MARKETPLACE_PRODUCTS.extend(product_row(*row) for row in ESSENTIAL_PRODUCT_ROWS)
