# 09. Deployment Configuration

OrganicMart is configured to deploy robustly using industry-standard tools.

## Architecture
1. **Nginx:** Acts as a reverse proxy. It listens for HTTP requests on Port 80. If a request is for `/static/` or `/media/`, Nginx serves it directly (unless WhiteNoise is fully handling static files). Otherwise, it passes the request to Gunicorn via a Unix socket.
2. **Gunicorn:** The WSGI HTTP Server. Django's development server (`runserver`) is single-threaded and insecure. Gunicorn acts as an interface between Nginx and Django, spawning multiple worker processes to handle hundreds of concurrent users.
3. **WhiteNoise:** Integrated into `MIDDLEWARE` to allow Gunicorn to serve static files (CSS/JS) efficiently in production environments where setting up AWS S3 might be overkill.

## Production `settings.py` Checks
- `DEBUG = False`: Ensures detailed error tracebacks are not exposed to users.
- `ALLOWED_HOSTS`: Explicitly lists the domain names permitted to access the Django application to prevent Host Header attacks.
- `DATABASES`: Switches from SQLite to PostgreSQL via environment variables for ACID-compliant, concurrent transactions.
