# OrganicMart - E-Commerce Platform

OrganicMart is a professional, production-ready e-commerce platform built specifically for selling organic and natural products. It supports multiple users (Customers, Sellers, and Admin), order management, automated emails, reporting, and a responsive modern UI.

## 🚀 Tech Stack Used

*   **Backend:** Python, Django (v5.0)
*   **Database:** PostgreSQL (currently configured with SQLite for local development but fully compatible with PostgreSQL for production)
*   **Frontend:** HTML5, CSS3, Vanilla JavaScript, Bootstrap 5
*   **API / Data:** Django REST Framework (for chatbot/API integrations)
*   **Payment Gateway:** Razorpay (Integration ready)
*   **Other Tools:** FontAwesome (Icons), CKEditor (Rich text editing for blogs/products)

---

## 🛠️ Step-by-Step Setup Guide (Running Locally)

Follow these steps to run the project on your local machine:

**1. Create a Virtual Environment**
Open your terminal and run:
```bash
python -m venv venv
```

**2. Activate the Virtual Environment**
*   **Windows:** `.\venv\Scripts\activate`
*   **Mac/Linux:** `source venv/bin/activate`

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```

**4. Apply Database Migrations**
Create the database tables:
```bash
python manage.py migrate
```

**5. Create a Superuser (Admin)**
Run this command and follow the prompts to create an admin account:
```bash
python manage.py createsuperuser
```

**6. Generate Demo Data (Optional but recommended)**
To populate the website with products, categories, users, and coupons:
```bash
python manage.py create_initial_data
```

**7. Run the Server**
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in your browser.

---

## 💳 Manual Payment Gateway Integration (Razorpay)

Currently, the payment system supports Cash On Delivery (COD). To enable online payments using Razorpay, follow these exact steps:

**Step 1: Create a Razorpay Account**
1. Go to [Razorpay.com](https://razorpay.com/) and create a free merchant account.
2. Log in to the Razorpay Dashboard.
3. Switch to **"Test Mode"** (usually a toggle at the top or side).
4. Go to **Settings > API Keys** and click **Generate Key**.
5. You will get a `Key Id` and a `Key Secret`. Do not share these with anyone!

**Step 2: Configure Django Settings**
Open `config/settings.py` in your code editor and find these lines:
```python
# Razorpay
RAZORPAY_KEY_ID = os.getenv('RAZORPAY_KEY_ID')
RAZORPAY_KEY_SECRET = os.getenv('RAZORPAY_KEY_SECRET')
```
For local testing, you can temporarily hardcode your keys (make sure to use `.env` files when going live in production):
```python
RAZORPAY_KEY_ID = 'your_test_key_id_here'
RAZORPAY_KEY_SECRET = 'your_test_key_secret_here'
```

**Step 3: How the Flow Works (For your understanding)**
1. **Checkout (`apps/orders/views.py`):** When the user selects "Razorpay" and clicks "Place Order", the backend creates an order on Razorpay's servers using `razorpay_client.order.create()`.
2. **Frontend Payment Pop-up (`templates/orders/checkout.html`):** A script from Razorpay opens a payment modal. The user enters their card/UPI details.
3. **Verification (`apps/orders/views.py`):** Once payment is successful, Razorpay sends a `razorpay_payment_id` and `razorpay_signature` back to our server. We use HMAC-SHA256 to verify the signature ensuring the payment is authentic. If verified, the Order status is changed to `CONFIRMED`.

---

## 🎓 Interview Preparation Guide

This section contains the most frequently asked interview questions based on the architecture and code of this exact project.

### 1. How did you design the Database Architecture for the E-Commerce system?
**Answer:** I normalized the database into distinct apps to keep the code modular:
*   `accounts`: Manages custom Users (Admin, Seller, Customer) extending `AbstractUser`.
*   `products`: Contains `Category`, `Product`, `ProductImage` (for multiple images per product), and `Review`.
*   `carts`: Contains `Cart` and `CartItem` linked to the user's session or account.
*   `orders`: Contains `Order`, `OrderItem`, and `Payment` to track transaction history.

### 2. How did you handle Custom User Roles (Admin, Seller, Customer)?
**Answer:** I extended Django's standard `AbstractUser` model and added a `role` field using `models.TextChoices`. Depending on the user's role, I restricted access using custom decorators and mixins (e.g., Sellers can only access the seller dashboard to manage their own products, and Customers can only access their order history).

### 3. How does the Shopping Cart work?
**Answer:** The shopping cart is managed via database models (`Cart` and `CartItem`). When a user adds a product, I check if a `CartItem` for that product already exists in their `Cart`. If it does, I increment the quantity; otherwise, I create a new `CartItem`. For calculating totals, I used Django model properties (`@property`) like `cart.total_amount` which dynamically sums up the `line_total` of all associated items.

### 4. How do you ensure the system doesn't crash if a product price changes after an order is placed?
**Answer:** This is a very critical e-commerce concept. In the `OrderItem` model, I have a dedicated `price` field. During checkout, I copy the product's *current* price into the `OrderItem` record. Even if the admin changes the `Product` price later, the `OrderItem` retains the historical price at which the customer actually bought it.

### 5. What happens during the Checkout Process?
**Answer:**
1. The system verifies if the cart has items and checks stock availability.
2. A new `Order` record is created with the customer's shipping address.
3. `CartItem` records are transferred to `OrderItem` records.
4. The product stock is reduced (`product.stock -= item.quantity`).
5. The `Cart` is cleared.
6. A `Payment` record is generated (Pending for online, Success for COD).
7. An automated confirmation email is triggered using Django's `send_mail`.

### 6. How did you implement the Custom Admin Dashboard?
**Answer:** Instead of heavily customizing Django's built-in `/admin`, I created a bespoke dashboard under `apps/orders/dashboard_views.py`. This gave me complete control over the UI (using Bootstrap 5) and allowed me to easily implement complex features like daily sales charts, CSV report exports, and custom order status update workflows, which are difficult to achieve in the default Django admin.

### 7. How are you serving Static and Media files?
**Answer:** Static files (CSS, JS) are served from the `static/` directory using `STATIC_URL`. Media files (User uploaded images like product photos) are saved to the `media/` directory and served via `MEDIA_URL`. In development mode (`DEBUG=True`), I added `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` to `urls.py` so Django can serve these files.

### 8. Why did you use Bootstrap 5 instead of Tailwind CSS?
**Answer:** I chose Bootstrap 5 because it provides a robust, pre-built component system (like Carousels, Navbars, Accordions) that allows for rapid UI development and ensures cross-browser compatibility out-of-the-box. It keeps the HTML relatively clean and is standard in many enterprise environments.

### 9. How did you optimize database queries to avoid the N+1 problem?
**Answer:** In views where I needed to list orders and their items or products and their categories, I used Django's `select_related()` for foreign keys (like fetching a Product's Category) and `prefetch_related()` for reverse foreign keys or many-to-many relationships (like fetching all OrderItems for an Order). This drastically reduces the number of SQL queries executed.
