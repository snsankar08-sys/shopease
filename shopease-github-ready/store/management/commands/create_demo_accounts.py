from django.contrib.auth.models import User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create local demo user and admin accounts for testing ShopEase."

    def handle(self, *args, **options):
        accounts = [
            {
                "username": "customer",
                "email": "customer@example.com",
                "password": "customer123",
                "is_staff": False,
                "is_superuser": False,
            },
            {
                "username": "admin",
                "email": "admin@example.com",
                "password": "admin123",
                "is_staff": True,
                "is_superuser": True,
            },
        ]

        for account in accounts:
            user, created = User.objects.get_or_create(
                username=account["username"],
                defaults={
                    "email": account["email"],
                    "is_staff": account["is_staff"],
                    "is_superuser": account["is_superuser"],
                },
            )
            user.email = account["email"]
            user.is_staff = account["is_staff"]
            user.is_superuser = account["is_superuser"]
            user.set_password(account["password"])
            user.save()

            action = "Created" if created else "Updated"
            self.stdout.write(
                self.style.SUCCESS(
                    f"{action} {account['username']} / {account['password']}"
                )
            )
