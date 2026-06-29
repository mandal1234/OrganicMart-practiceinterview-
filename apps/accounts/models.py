from django.db import models
from django.contrib.auth.models import AbstractUser

# (English) Custom User model extending Django's default AbstractUser.
# (Hindi) Yeh humara custom User model hai jo Django ke default user ko extend karta hai.
class User(AbstractUser):
    # (English) Defining user roles using TextChoices for cleaner code.
    # (Hindi) User ke roles define kiye gaye hain.
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        SELLER = "SELLER", "Seller"
        CUSTOMER = "CUSTOMER", "Customer"

    # Fields
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.CUSTOMER)
    email = models.EmailField(unique=True) # Email unique honi chahiye login ke liye
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    # (English) We use email to login instead of username.
    # (Hindi) Username ki jagah hum email se login karenge.
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def get_role_display_label(self):
        """
        (English) Returns the readable label for the user's role.
        (Hindi) User ke role ka naam return karta hai (e.g., 'Customer').
        """
        # Django automatically provides get_role_display() for fields with choices.
        return self.get_role_display()

    def __str__(self):
        return self.email


# (English) Model to store user addresses (billing and shipping).
# (Hindi) User ke alag-alag addresses save karne ke liye model.
class Address(models.Model):
    class AddressType(models.TextChoices):
        BILLING = "BILLING", "Billing"
        SHIPPING = "SHIPPING", "Shipping"

    # (English) Link address to the user. Cascade means if user is deleted, address is deleted.
    # (Hindi) User se link kiya hai. User delete hone par address bhi delete ho jayega.
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="India")
    
    address_type = models.CharField(max_length=50, choices=AddressType.choices, default=AddressType.SHIPPING)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.street}, {self.city} - {self.postal_code}"


# (English) Extra details for normal customers.
# (Hindi) Customers ki extra details save karne ke liye model.
class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="customer_profile")
    phone = models.CharField(max_length=20, blank=True, null=True)
    profile_picture = models.ImageField(upload_to="profiles/customers/", blank=True, null=True)

    def __str__(self):
        return f"Customer Profile: {self.user.email}"


# (English) Extra details for sellers (vendors).
# (Hindi) Sellers (dukaandaaro) ki business details save karne ke liye model.
class SellerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="seller_profile")
    business_name = models.CharField(max_length=255)
    gstin = models.CharField(max_length=50, blank=True, null=True)
    organic_certification_number = models.CharField(max_length=100, blank=True, null=True)
    
    bank_account_number = models.CharField(max_length=100, blank=True, null=True)
    ifsc_code = models.CharField(max_length=20, blank=True, null=True)
    
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    is_approved = models.BooleanField(default=False) # Admin needs to approve sellers

    def __str__(self):
        return self.business_name


# (English) Model to store newsletter subscribers.
# (Hindi) Jo log newsletter subscribe karenge, unki email yahan save hogi.
class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.email


# (English) Log/Draft for manual promotional emails sent from admin.
# (Hindi) Admin panel se bheje gaye emails ka record rakhne ke liye model.
class NewsletterEmail(models.Model):
    subject = models.CharField(max_length=255)
    content = models.TextField()
    is_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject
