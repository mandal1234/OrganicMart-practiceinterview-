from django.db import models
from apps.accounts.models import User
from apps.products.models import Product


class Cart(models.Model):
    """
    Shopping Cart for users.
    (Users ke liye shopping cart.)
    """
    # Link cart to a user if logged in
    # (Agar user logged in hai, toh user se link karo)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Store session key for guest users
    # (Bina login wale users ke liye session key save karo)
    session_key = models.CharField(max_length=255, null=True, blank=True)
    
    # Track when the cart was created
    # (Cart kab banaya gaya tha, uska time save karo)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_total(self):
        """
        Calculate total cost of all items in the cart.
        (Cart ke saare items ki total cost calculate karo.)
        """
        total = 0
        for item in self.items.all():
            total += item.get_cost()
        return total

    def get_total_quantity(self):
        """
        Calculate total number of items based on quantity.
        (Sabhi items ki quantity ka total nikalo.)
        """
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        if self.user:
            return f"Cart of {self.user.username}"
        return f"Guest Cart ({self.session_key})"


class CartItem(models.Model):
    """
    Items added to a Shopping Cart.
    (Shopping Cart mein daale gaye items.)
    """
    # The cart this item belongs to
    # (Ye item kis cart ka hissa hai)
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    
    # The product being purchased
    # (Kaunsa product kharida ja raha hai)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    
    # How many items are being bought
    # (Kitni quantity kharidi ja rahi hai)
    quantity = models.PositiveIntegerField(default=1)

    def get_cost(self):
        """
        Get the total cost for this item based on quantity.
        (Quantity ke hisaab se is item ki total cost nikalo.)
        """
        # get_price is a property on the Product model
        # (get_price Product model ki property hai)
        return self.product.get_price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class Wishlist(models.Model):
    """
    Wishlist to save favorite products.
    (Pasandida products save karne ke liye wishlist.)
    """
    # The user who saved the product
    # (Jis user ne product save kiya)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wishlist")
    
    # The product saved for later
    # (Jo product baad ke liye save kiya gaya)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    
    # When it was added
    # (Kab add kiya gaya tha)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # A user can only add a specific product to wishlist once
        # (Ek user ek product ko sirf ek baar wishlist me add kar sakta hai)
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username}'s Wishlist: {self.product.name}"
