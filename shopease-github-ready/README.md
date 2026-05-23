# ShopEase

ShopEase is a beginner-friendly marketplace-style online store built with Django, HTML, CSS, JavaScript, Bootstrap 5, and Django ORM. It now includes product management, order tracking, role-based access, JSON backend APIs, and PostgreSQL-ready database configuration.

## Key Features

- Product catalog with search, categories, ratings, discounts, product images, and pagination
- Session-backed cart with add, update quantity, remove item, and total calculation
- Login-required checkout with stock validation
- User registration, login, logout, password hashing, and session handling
- Role-based access:
  - Users can browse, checkout, and track their own orders
  - Staff/Admin users can manage products and update order status
- Staff dashboard for products, orders, revenue, and low-stock inventory
- Order tracking timeline for customers
- Backend JSON APIs for product and order management
- SQLite by default for easy local setup
- PostgreSQL integration through environment variables or `DATABASE_URL`
- Django admin panel still available for advanced management

## Project Structure

```text
ShopEase/
├── manage.py
├── requirements.txt
├── docker-compose.yml
├── README.md
├── shopease/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── store/
│   ├── __init__.py
│   ├── admin.py
│   ├── api.py
│   ├── apps.py
│   ├── cart.py
│   ├── context_processors.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── templatetags/
│   │   └── currency.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_products.py
│   └── migrations/
│       ├── 0001_initial.py
│       └── 0002_product_marketplace_fields.py
├── templates/
│   └── store/
│       ├── base.html
│       ├── home.html
│       ├── product_detail.html
│       ├── cart.html
│       ├── checkout.html
│       ├── login.html
│       ├── register.html
│       ├── order_success.html
│       ├── order_history.html
│       ├── order_detail.html
│       ├── staff_dashboard.html
│       ├── manage_products.html
│       ├── product_form.html
│       └── manage_orders.html
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── main.js
└── media/
    └── products/
```

## Local Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Run migrations.

```bash
python manage.py migrate
```

4. Create an admin user.

```bash
python manage.py createsuperuser
```

5. Add marketplace demo products.

```bash
python manage.py seed_products --fresh
```

Create simple demo login accounts:

```bash
python manage.py create_demo_accounts
```

Demo accounts:

```text
customer / customer123
admin / admin123
```

6. Run the server.

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

Admin dashboard:

```text
http://127.0.0.1:8000/dashboard/
```

Django admin:

```text
http://127.0.0.1:8000/admin/
```

## PostgreSQL Setup

SQLite works by default. To practice with PostgreSQL, start the included database service:

```bash
docker compose up -d
```

Then set the database URL.

Windows PowerShell:

```powershell
$env:DATABASE_URL="postgresql://shopease:shopease@localhost:5432/shopease"
```

macOS or Linux:

```bash
export DATABASE_URL="postgresql://shopease:shopease@localhost:5432/shopease"
```

Run migrations and seed data again:

```bash
python manage.py migrate
python manage.py seed_products --fresh
```

Alternative PostgreSQL variables:

```text
DB_ENGINE=postgresql
POSTGRES_DB=shopease
POSTGRES_USER=shopease
POSTGRES_PASSWORD=shopease
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

## Role-Based Access

- Normal users can browse products, add to cart, checkout, and track their own orders.
- Staff users can open `/dashboard/`, manage products, view all orders, and update order statuses.
- Django superusers are staff users and can also use `/admin/`.

To make an existing user staff:

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
user = User.objects.get(username="your_username")
user.is_staff = True
user.save()
```

## Backend API Endpoints

The APIs use Django session authentication. Staff-only write requests need a logged-in staff/admin user.

Products:

```text
GET    /api/products/
POST   /api/products/                 staff only
GET    /api/products/<id>/
PUT    /api/products/<id>/             staff only
PATCH  /api/products/<id>/             staff only
DELETE /api/products/<id>/             staff only
```

Orders:

```text
GET    /api/orders/                    user sees own orders, staff sees all
GET    /api/orders/<id>/               user sees own order, staff sees any
PATCH  /api/orders/<id>/               staff only, updates status
PUT    /api/orders/<id>/               staff only, updates status
```

Example product API body:

```json
{
  "name": "Demo Product",
  "brand": "ShopEase",
  "description": "Created through the product API.",
  "price": "1499.00",
  "original_price": "1999.00",
  "stock": 10,
  "rating": "4.4",
  "review_count": 12,
  "delivery_label": "Free delivery",
  "category": "Demo Category"
}
```

Example order status update:

```json
{
  "status": "shipped"
}
```

Allowed order statuses:

```text
pending, processing, shipped, delivered, cancelled
```

## Tests

Run:

```bash
python manage.py test
```

The tests cover:

- Product catalog rendering
- Cart add, update, and remove
- Login-required checkout
- Order creation and stock reduction
- Product API read/write permissions
- Staff order status API updates

## Main Modules

`shopease/settings.py` configures apps, templates, static/media files, auth redirects, SQLite, and PostgreSQL environment support.

`store/models.py` defines categories, products, orders, order items, marketplace fields, and order tracking steps.

`store/views.py` contains the HTML pages for browsing, cart, checkout, authentication, dashboard, product management, and order management.

`store/api.py` contains JSON APIs for product and order management.

`store/forms.py` contains registration, login, checkout, product, and order status forms.

`store/cart.py` manages the session-backed cart.

`store/admin.py` registers products, categories, and orders in Django admin.

`templates/store/` contains the Bootstrap 5 UI.

`static/css/styles.css` contains the marketplace styling.

`store/management/commands/seed_products.py` loads demo marketplace products and product images.

`store/management/commands/create_demo_accounts.py` creates simple local login accounts for testing user and admin flows.

## Production Notes

Before production, set `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=False`, configure `DJANGO_ALLOWED_HOSTS`, use HTTPS, use PostgreSQL, and serve static/media files through production-ready storage.
