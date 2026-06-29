# 10. Complete Project Flow

This outlines the chronological journey of a user interacting with OrganicMart.

## 1. Landing Page
- User visits the homepage. 
- Django fetches `Product.objects.filter(is_active=True)` for the Featured Products section.
- User can browse Categories.

## 2. Authentication
- User clicks "Login/Register".
- Registration validates data using a Django `ModelForm`, creating a `User` and a `CustomerProfile` using Django Signals (`post_save`).
- Login creates a Session and sets a Cookie in the user's browser.

## 3. Shopping Cart
- User clicks "Add to Cart" on a product.
- Frontend JS sends an AJAX POST request to `/cart/add/`.
- Backend retrieves or creates a `CartItem`.
- Backend responds with JSON containing the new total and subtotal.
- Frontend JS updates the cart badge and subtotal dynamically without refreshing.

## 4. Checkout & Payment
- User navigates to Checkout.
- Submits shipping address.
- Backend calculates grand total and creates an `Order` object (status: Pending).
- Backend calls Razorpay API to generate a `razorpay_order_id`.
- Razorpay Checkout modal appears. User pays.
- Razorpay sends success callback with `razorpay_signature`.
- Backend verifies signature. If valid, `Order.is_paid` becomes `True`, Cart is emptied, and items are copied to `OrderItem`.

## 5. Post-Purchase
- User is redirected to a Success page.
- Seller dashboard updates with the new order.
- Admin can track order analytics via the Django Admin panel.
