# 05. Database Design

OrganicMart uses a highly normalized relational database design to ensure data integrity.

## Key Models & Relationships

### Accounts App
1. **User:** Inherits from `AbstractUser`. Adds fields: `role` (Customer, Seller, Admin), `phone_number`.
2. **CustomerProfile / SellerProfile:** `OneToOneField` to `User`. Separates role-specific data (e.g., Seller's GSTIN and Certification) from the core authentication model.
3. **Address:** `ForeignKey` to `User`. Users can have multiple addresses (Home, Office).

### Products App
1. **Category:** `name`, `slug`.
2. **Product:** 
   - `ForeignKey` to `Category` (One Category has Many Products).
   - `ForeignKey` to `User` (seller).
   - Stores `price`, `stock`, `organic_certification_image`.
3. **Review:** `ForeignKey` to `Product` and `User`.

### Carts App
1. **Cart:** `ForeignKey` to `User`. Also uses `session_key` for guest users.
2. **CartItem:** 
   - `ForeignKey` to `Cart`.
   - `ForeignKey` to `Product`.
   - Stores `quantity`.

### Orders App
1. **Order:** `ForeignKey` to `User`. Stores a snapshot of shipping details, subtotal, GST, discount, and grand total.
2. **OrderItem:** 
   - `ForeignKey` to `Order`.
   - `ForeignKey` to `Product`.
   - Stores `price` at the exact time of purchase to ensure historical receipts are immutable even if product prices change later.
3. **Coupon:** Handles discount logic (`usage_limit`, `valid_to`).
4. **Payment:** `OneToOneField` to `Order`. Stores `razorpay_order_id`, `transaction_id`, and `signature`.

## Indexing & Constraints
- `slug` fields are heavily indexed to optimize URL lookups.
- `on_delete=models.CASCADE` is used safely (e.g., deleting a cart deletes its items), while `models.SET_NULL` or `PROTECT` should be used for Orders so customer purchase history isn't lost if a seller deletes a product.
