from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Order, Product


class BootstrapFormMixin:
    """Apply Bootstrap classes to form fields in one beginner-friendly place."""

    def apply_bootstrap_classes(self):
        for field in self.fields.values():
            css_class = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{css_class} form-control".strip()


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()
        self.fields["username"].help_text = "Choose a simple username you can remember."
        self.fields["email"].widget.attrs.update({"placeholder": "you@example.com"})
        self.fields["password1"].help_text = "Use at least 6 characters."
        self.fields["password2"].help_text = "Enter the same password again."

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    username = forms.CharField(label="Username or email")

    error_messages = {
        "invalid_login": "Enter the correct username/email and password. If you do not have an account, register first.",
        "inactive": "This account is inactive.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()
        self.fields["username"].widget.attrs.update({"placeholder": "Username or email"})
        self.fields["password"].widget.attrs.update({"placeholder": "Password"})

    def clean(self):
        username_or_email = self.cleaned_data.get("username")
        if username_or_email and "@" in username_or_email:
            user = User.objects.filter(email__iexact=username_or_email).first()
            if user:
                self.cleaned_data["username"] = user.get_username()
        return super().clean()


class CheckoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "address", "city", "postal_code"]
        widgets = {
            "email": forms.EmailInput(),
            "address": forms.TextInput(attrs={"placeholder": "House number, street, area"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        allowed = set("0123456789+-() ")
        if any(character not in allowed for character in phone):
            raise forms.ValidationError("Enter a valid phone number.")
        if len(phone) < 7:
            raise forms.ValidationError("Phone number is too short.")
        return phone

    def clean_postal_code(self):
        postal_code = self.cleaned_data["postal_code"].strip()
        if len(postal_code) < 4:
            raise forms.ValidationError("Postal code is too short.")
        return postal_code


class ProductForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name",
            "brand",
            "description",
            "price",
            "original_price",
            "image",
            "stock",
            "rating",
            "review_count",
            "delivery_label",
            "is_featured",
            "category",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "is_featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()
        self.fields["is_featured"].widget.attrs["class"] = "form-check-input"
        self.fields["image"].widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get("price")
        original_price = cleaned_data.get("original_price")

        if original_price and price and original_price < price:
            self.add_error("original_price", "Original price should be greater than or equal to selling price.")

        return cleaned_data


class OrderStatusForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap_classes()
