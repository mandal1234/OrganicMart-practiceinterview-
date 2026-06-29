# 07. REST APIs

OrganicMart provides JSON-based REST APIs using Django REST Framework (DRF), preparing the backend for future mobile application integration.

## Base URL: `/api/`

### 1. Authentication Endpoints
* `POST /api/token/`: Submit username and password. Returns `access` and `refresh` JWTs.
* `POST /api/token/refresh/`: Submit a valid refresh token to get a new access token.
* `GET /api/me/`: Returns profile details for the currently authenticated user.

### 2. Catalog Endpoints
* `GET /api/categories/`: Lists all active product categories.
* `GET /api/products/`: Lists all products. Supports filtering (e.g., `?category=fruits`) and searching.
* `GET /api/products/<slug>/`: Detailed view of a single product.
* `POST /api/products/<slug>/reviews/`: Submit a review (Requires authentication).

### 3. Cart & Order Endpoints
* `GET /api/cart/`: Fetch the current user's cart and item totals.
* `POST /api/cart/items/`: Add a product to the cart.
* `DELETE /api/cart/items/<id>/`: Remove an item from the cart.
* `GET /api/orders/`: List past orders for the authenticated user.
* `GET /api/orders/<id>/`: Get specific order details.

## Serializers
Serializers translate Django ORM QuerySets into JSON formats. For example, `ProductSerializer` converts `Product` model instances and nests `CategorySerializer` to provide category details within the product payload.
