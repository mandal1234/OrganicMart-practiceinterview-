# 04. Request Lifecycle

This document explains the step-by-step lifecycle of an HTTP request in OrganicMart.

## Example Scenario: User visits a Product Detail Page

1. **Browser Request:** The user clicks a product link (`/products/apple/`). The browser sends an HTTP GET request to the server.
2. **Reverse Proxy (Nginx):** In production, Nginx receives the request. Since `/products/apple/` is not a static file path (like `/static/`), Nginx forwards it to the Gunicorn WSGI server.
3. **WSGI Server (Gunicorn):** Gunicorn translates the raw HTTP request into a Python dictionary (`environ`) and passes it to Django's WSGI application.
4. **Django Middleware Stack:** The request passes through Django's middleware top-down (defined in `config/settings.py`). 
   - `SecurityMiddleware`: Enforces HTTPS rules.
   - `SessionMiddleware`: Extracts the session ID from cookies.
   - `AuthenticationMiddleware`: Uses the session ID to attach a `User` object to the `request` (either AnonymousUser or a logged-in User).
5. **URL Routing (`urls.py`):** 
   - The Root URLConf (`config/urls.py`) matches `products/` and includes `apps.products.urls`.
   - `apps/products/urls.py` matches `<slug:slug>/` and routes the request to the `product_detail` view.
6. **View Logic (`views.py`):** 
   - The view executes `get_object_or_404(Product, slug='apple', is_active=True)`.
7. **Database Query (ORM):** 
   - The Django ORM translates this Python code into an SQL query (`SELECT * FROM products_product WHERE slug='apple' AND is_active=True`).
   - SQLite/PostgreSQL executes the query and returns the data row.
   - The ORM converts the row back into a Python `Product` object.
8. **Template Rendering:** 
   - The view passes the `Product` object inside a context dictionary to `product_detail.html`.
   - The Django Template Engine processes the template, executing tags (like `{% extends 'base.html' %}`) and replacing variables (like `{{ product.name }}`) with actual string values.
9. **Response Generation:** Django returns an `HttpResponse` object containing the final HTML string.
10. **Middleware Return:** The response passes back up the middleware chain (e.g., setting cookies if needed).
11. **Gunicorn to Nginx to Browser:** The HTTP response travels back to the user's browser, which renders the visual page.
