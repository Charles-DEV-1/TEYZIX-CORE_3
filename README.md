# Enterprise API Gateway & Multi-Service Integration Platform

Backend Web Development task BEWD-3 for the TEYZIX CORE Internship Program.

This project is a Flask-based enterprise API gateway that centralizes authentication, API versioning, request logging, rate limiting, response formatting, caching, service modules, admin APIs, reports, notifications, and health monitoring.

## Features

- JWT authentication with access and refresh tokens
- User registration, login, logout, email verification, password reset flow
- Role-based access control for admin APIs
- Versioned REST APIs under `/api/v1`
- Products, orders, notifications, reports, users, and activity logs
- PostgreSQL database with SQLAlchemy models and relationships
- Redis cache with in-memory fallback
- Product-list cache expiration and invalidation
- Request logging with response time tracking
- Rate limiting by client IP
- Security headers and CORS configuration
- Background thread helper for async notification sending
- Swagger/OpenAPI documentation at `/apidocs/`
- Health endpoint with database, cache, uptime, and system information
- Postman collection for local API testing

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-JWT-Extended
- Flask-Bcrypt
- PostgreSQL
- Redis
- Flasgger / Swagger
- Pytest
- Gunicorn

## Project Structure

```text
enterprise_api/
  auth/              Authentication routes
  products/          Product service routes
  orders/            Order service routes
  notifications/     Notification routes and mail service
  reports/           Reporting routes
  admin/             Admin dashboard APIs
  gateway/           Request middleware, rate limiting, logging, RBAC helpers
  health/            Health monitoring endpoint
  models/            SQLAlchemy database models
  utils/             Cache, validators, activity helpers
  background/        Background task helper
  config/            Environment-based configuration
  swagger/           Swagger configuration
tests/               API tests
postman_collection.json
app.py
seed.py
```

## Environment Variables

Create a `.env` file from `.env.example`.

```env
SECRET_KEY=change-me
JWT_SECRET_KEY=jwt-secret
DATABASE_URL=postgresql://postgres:password@localhost:5432/customer_support
TEST_DATABASE_URL=postgresql://postgres:password@localhost:5432/customer_support_test
REDIS_URL=redis://localhost:6379/0
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=
MAIL_PASSWORD=
MAIL_DEFAULT_SENDER=noreply@example.com
RATE_LIMIT=100
REQUIRE_AUTH_FOR_PRODUCTS=true
REQUIRE_ADMIN_FOR_REPORTS=true
```

The application is configured for PostgreSQL. It does not fall back to SQLite.

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set FLASK_APP=app.py
flask db init
flask db migrate -m "initial schema"
flask db upgrade
flask run
```

Base URL:

```text
http://localhost:5000
```

Swagger UI:

```text
http://localhost:5000/apidocs/
```

## API Documentation

Swagger/OpenAPI documentation is available at:

```text
http://localhost:5000/apidocs/
```

The generated Swagger spec is available at:

```text
http://localhost:5000/apispec_1.json
```

The Swagger documentation lists available endpoints, request bodies, response formats, authentication requirements, and status codes.

## Database Schema

`users`

- `id`: primary key
- `email`: unique user email
- `password`: bcrypt password hash
- `name`: optional display name
- `verified`: email verification status
- `role`: `user` or `admin`
- `active`: account suspension status
- `created_at`, `updated_at`

`products`

- `id`: primary key
- `name`: required product name
- `description`: optional product description
- `price`: numeric price
- `stock`: inventory count
- `created_at`, `updated_at`

`orders`

- `id`: primary key
- `user_id`: foreign key to `users.id`
- `total`: numeric order total
- `status`: `pending`, `processing`, `completed`, or `cancelled`
- `created_at`, `updated_at`

`notifications`

- `id`: primary key
- `user_id`: optional foreign key to `users.id`
- `recipient`: email recipient
- `subject`: message subject
- `body`: message body
- `sent`: send status
- `created_at`, `updated_at`

`activity_logs`

- `id`: primary key
- `user_id`: optional foreign key to `users.id`
- `action`: event or request name
- `payload`: JSON metadata including status and duration
- `created_at`, `updated_at`

## Main API Endpoints

Authentication:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/verify`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/status`
- `POST /api/v1/auth/forgot-password`
- `POST /api/v1/auth/reset-password`

Products:

- `POST /api/v1/products/`
- `GET /api/v1/products/`
- `GET /api/v1/products/<id>`
- `PUT /api/v1/products/<id>`
- `DELETE /api/v1/products/<id>`

Orders:

- `POST /api/v1/orders/`
- `GET /api/v1/orders/`
- `GET /api/v1/orders/<id>`
- `PUT /api/v1/orders/<id>`
- `DELETE /api/v1/orders/<id>`

Notifications:

- `POST /api/v1/notifications/`
- `GET /api/v1/notifications/`

Reports and Admin:

- `GET /api/v1/reports/summary`
- `GET /api/v1/admin/stats`
- `GET /api/v1/admin/users`
- `GET /api/v1/admin/users/<id>`
- `POST /api/v1/admin/users/<id>/suspend`
- `POST /api/v1/admin/users/<id>/activate`
- `GET /api/v1/admin/audit`

Health:

- `GET /health/`

## Authentication Flow

1. Register a user with `POST /api/v1/auth/register`.
2. Verify the user with `POST /api/v1/auth/verify`.
3. Log in with `POST /api/v1/auth/login`.
4. Use the returned access token in protected routes:

```text
Authorization: Bearer <access_token>
```

Orders are created for the authenticated user, so the recommended order body is:

```json
{
  "total": 99.99
}
```

## Postman

Import `postman_collection.json` into Postman. Run the auth requests first, then use the saved `access_token` for protected endpoints.

Use trailing slashes for collection routes such as:

```text
/api/v1/products/
/api/v1/orders/
/api/v1/notifications/
```

## Testing

Create a separate PostgreSQL test database and set `TEST_DATABASE_URL`.

```bash
set TEST_DATABASE_URL=postgresql://postgres:password@localhost:5432/customer_support_test
pytest -q
```

The tests intentionally refuse to use the development database because they drop and recreate tables during setup.

## Deployment

Render deployment example:

1. Create a new Web Service on Render.
2. Set build command: `pip install -r requirements.txt`.
3. Set start command: `gunicorn app:app --bind 0.0.0.0:$PORT`.
4. Add environment variables from `.env.example`.
5. Attach a PostgreSQL database and Redis instance.
6. Run migrations before production traffic.

## Feature Flags

- `REQUIRE_AUTH_FOR_PRODUCTS`: require JWT for product creation when set to `true`.
- `REQUIRE_ADMIN_FOR_REPORTS`: require admin JWT claims for reports when set to `true`.
