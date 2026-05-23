"""WSGI config for ShopEase."""
import os

from django.core.wsgi import get_wsgi_application


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "shopease.settings")

application = get_wsgi_application()
