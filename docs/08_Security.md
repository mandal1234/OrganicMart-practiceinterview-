# 08. Security Measures

OrganicMart implements multiple layers of security leveraging Django's robust built-in protections and best practices.

## 1. Environment Variables (Dotenv)
Sensitive information such as `SECRET_KEY`, `DB_PASSWORD`, and `RAZORPAY_API_KEY` are strictly kept out of the source code. They are loaded via `python-dotenv` from a `.env` file that is listed in `.gitignore`.

## 2. SQL Injection Prevention
By exclusively using Django's ORM (e.g., `Product.objects.get(slug=slug)`) instead of raw SQL queries, parameters are automatically escaped and parameterized by the underlying database driver (psycopg2/sqlite3), entirely preventing SQL Injection attacks.

## 3. Cross-Site Request Forgery (CSRF)
All HTML forms using the `POST` method include the `{% csrf_token %}` template tag. Django's `CsrfViewMiddleware` strictly verifies this token against the user's session cookie, preventing attackers from forging requests from external sites.

## 4. Cross-Site Scripting (XSS)
Django's Template Language automatically escapes all variables. If a user inputs `<script>alert('xss')</script>` in a product review, it is safely rendered as literal text `&lt;script&gt;` on the page, preventing malicious script execution in other users' browsers.

## 5. Payment Security
The Razorpay integration relies on Backend Signature Verification. The frontend payment success callback is never trusted blindly. The backend securely uses `razorpay_client.utility.verify_payment_signature()` with the secret key to ensure the payment response wasn't spoofed.

## 6. Access Control & Authorization
Views handling sensitive logic (like `/checkout/`) are protected via the `@login_required` decorator. Model modifications in views check if `request.user` owns the object to prevent Horizontal Privilege Escalation.
