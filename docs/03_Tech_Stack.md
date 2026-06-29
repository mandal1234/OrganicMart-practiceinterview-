# 03. Tech Stack

OrganicMart is built using a modern, scalable technology stack focused on rapid development, security, and maintainability.

## Backend
* **Python 3:** Core programming language.
* **Django 5:** High-level web framework used for routing, ORM, authentication, and templating.
* **Django REST Framework (DRF):** Used to build JSON-based REST APIs (`apps/api`).
* **Simple JWT:** Used for issuing Access and Refresh tokens for API authentication.

## Database
* **SQLite:** Used for local development (file-based, zero configuration).
* **PostgreSQL:** Configured in `settings.py` (via `os.getenv('USE_POSTGRES')`) for production. It is ACID-compliant and handles concurrent e-commerce transactions effectively.

## Frontend
* **HTML5 / CSS3:** Structure and custom styling.
* **Bootstrap 5:** CSS framework for responsive grids, cards, modals, and rapid UI development.
* **Vanilla JavaScript:** Used for DOM manipulation and Fetch API (AJAX) to update the cart dynamically without page reloads.
* **Django Template Language (DTL):** Used for rendering server-side HTML dynamically.

## Third-Party Libraries
* **Razorpay:** Payment gateway API for handling secure checkouts.
* **Pillow:** Image processing library required by Django's `ImageField`.
* **Django CKEditor:** Provides a rich-text WYSIWYG editor in the Django Admin for product descriptions and blog posts.
* **Python-Dotenv:** Manages environment variables (`.env`) to keep secrets (like `SECRET_KEY` and API keys) out of the source code.

## Deployment & Server
* **Gunicorn:** Python WSGI HTTP server to handle concurrent requests in production.
* **WhiteNoise:** Middleware that allows Gunicorn to serve static files (CSS/JS) efficiently in production.
* **Nginx:** Reverse proxy server that handles HTTPS, SSL termination, and routes traffic to Gunicorn.
