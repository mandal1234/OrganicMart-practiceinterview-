# 16. Quick Revision Cheat Sheet

Review this 5 minutes before your interview.

## 1. Core Architecture
- **MVT:** Model (Database), View (Logic), Template (UI).
- **Request Cycle:** Nginx -> Gunicorn -> Django (Middleware -> URL -> View -> Model -> Template) -> Browser.
- **Monolith:** All code, HTML, and DB in one place. Best for startups.

## 2. Core Concepts
- **ORM:** Object-Relational Mapper. Writes SQL for you. Lazy evaluation.
- **N+1 Problem:** Looping over objects and querying foreign keys inside the loop. 
  - *Fix:* Use `select_related()` (for FKs) and `prefetch_related()` (for M2M).
- **Migrations:** `makemigrations` (writes python blueprint), `migrate` (executes SQL to change DB schema).

## 3. Web Fundamentals
- **Session vs Cookie:** Cookies live in the browser. Sessions live in the database. Django uses a cookie to store the `sessionid` which maps to the database.
- **JWT (JSON Web Token):** Stateless. Token holds the user data. Does not require a database lookup.
- **Access vs Refresh Token:** Access is short-lived for security. Refresh is long-lived to silently get a new Access token.

## 4. Security (MUST KNOW)
- **CSRF:** Cross-Site Request Forgery. Fixed by `{% csrf_token %}` which validates POST requests.
- **XSS:** Cross-Site Scripting. Fixed by Django's auto-escaping templates.
- **SQL Injection:** Fixed by using Django ORM instead of raw string SQL queries.
- **Payment Security:** ALWAYS verify Razorpay signature on the backend to prevent faked success callbacks.

## 5. Important Commands
- `python manage.py runserver` (Dev server)
- `python manage.py makemigrations`
- `python manage.py migrate`
- `python manage.py createsuperuser`
- `pip freeze > requirements.txt`
- `gunicorn config.wsgi:application` (Prod server)

## 6. Pro-Tips
- Never say "I don't know". Say "I haven't used that specific library, but it sounds similar to X. I would read the documentation to implement it."
- Always talk about the *business value* of your code.
- If asked about scaling, mention **Database Indexes** and **Caching (Redis)** before mentioning buying larger servers.
