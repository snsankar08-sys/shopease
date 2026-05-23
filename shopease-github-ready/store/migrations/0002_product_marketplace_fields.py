# Generated for the ShopEase marketplace catalog update.
import decimal

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("store", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="brand",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="product",
            name="delivery_label",
            field=models.CharField(default="Free delivery", max_length=100),
        ),
        migrations.AddField(
            model_name="product",
            name="is_featured",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="product",
            name="original_price",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=10,
                null=True,
                validators=[django.core.validators.MinValueValidator(decimal.Decimal("0.01"))],
            ),
        ),
        migrations.AddField(
            model_name="product",
            name="rating",
            field=models.DecimalField(
                decimal_places=1,
                default=decimal.Decimal("4.2"),
                max_digits=3,
                validators=[
                    django.core.validators.MinValueValidator(decimal.Decimal("0.0")),
                    django.core.validators.MaxValueValidator(decimal.Decimal("5.0")),
                ],
            ),
        ),
        migrations.AddField(
            model_name="product",
            name="review_count",
            field=models.PositiveIntegerField(default=0),
        ),
    ]
