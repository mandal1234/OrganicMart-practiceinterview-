# 06. Authentication

OrganicMart handles authentication using two paradigms: Django Sessions for standard web users, and JSON Web Tokens (JWT) for API clients.

## Web Authentication (Sessions)
- **Login:** Users authenticate using `username`/`email` and password. Django verifies the hash using the PBKDF2 algorithm.
- **Session Cookie:** Upon successful login, Django generates a unique `sessionid`, stores user state in the `django_session` table, and sends the `sessionid` as an HttpOnly cookie to the browser.
- **Middleware:** On subsequent requests, `AuthenticationMiddleware` reads the cookie and populates `request.user`.

## API Authentication (JWT)
- Implemented via `djangorestframework-simplejwt`.
- **Token Pair:** When a client POSTs credentials to `/api/token/`, the server returns an **Access Token** (short-lived, e.g., 15 mins) and a **Refresh Token** (long-lived, e.g., 7 days).
- **Stateless:** The server does not query the database to verify the access token; it simply decodes the JWT using the `SECRET_KEY` signature.
- **Refresh Flow:** When the Access Token expires, the client sends the Refresh Token to `/api/token/refresh/` to obtain a new Access Token.

## Roles & Permissions
- The custom `User` model defines a `role` field (Customer, Seller, Admin).
- Views and API endpoints are protected using decorators (`@login_required`) and DRF Permission Classes (`IsAuthenticated`, custom `IsSeller`).
