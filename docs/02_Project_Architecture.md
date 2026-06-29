# 02. Project Architecture

OrganicMart follows a classic Monolithic Web Architecture, leveraging Django's MVT (Model-View-Template) pattern.

## High-Level Architecture Diagram

```mermaid
graph TD
    Client[Browser/Mobile App] -->|HTTP/HTTPS| Nginx[Nginx Reverse Proxy]
    Nginx -->|Static Files| Static[WhiteNoise / File System]
    Nginx -->|Dynamic Requests| Gunicorn[Gunicorn WSGI Server]
    Gunicorn --> Django[Django Application]
    
    subgraph Django Framework
        URLs[urls.py] --> Views[views.py / api.py]
        Views --> Models[models.py]
        Models --> ORM[Django ORM]
        Views --> Templates[HTML/CSS/JS]
    end
    
    ORM <--> Database[(SQLite / PostgreSQL)]
    Views <--> ThirdParty[Razorpay API]
```

## Django MVT (Model-View-Template) Flow
1. **Model:** Defined in `models.py` inside each app (`accounts`, `products`, `orders`). Handles data schema and relationships.
2. **View:** Defined in `views.py`. Acts as the controller. Retrieves data from models via the ORM and passes it to templates or serializers.
3. **Template:** Defined in the `templates/` directory. Renders dynamic HTML using Django Template Language (DTL).

## Django REST Framework (DRF) Layer
OrganicMart exposes APIs via DRF (routed through `apps/api/urls.py`). 
- Instead of rendering Templates, the API views pass QuerySets to `serializers.py`, which return JSON data to the client.
- Secured using `rest_framework_simplejwt`.

## Pluggable App Structure
The project is split into isolated apps for maintainability:
- `accounts`: Custom User model, Profiles, Authentication.
- `products`: Catalog, Categories, Reviews.
- `carts`: Cart logic, Wishlists.
- `orders`: Checkout, Razorpay Payments, Coupons.
- `api`: Aggregated API endpoints.
- `blog`: Articles and Tags.
