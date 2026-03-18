# Bookstore Microservice Architecture - Technical Report

## Table of Contents
1. Executive Summary
2. System Architecture Overview
3. Service Architecture Diagrams
4. API Documentation
5. Data Models
6. Service Dependencies
7. Tech Stack
8. Conclusion

---

## 1. Executive Summary

This technical report documents the architecture of a Django-based microservice system for an online bookstore. The system consists of 12 microservices, each responsible for specific business domains. The architecture follows modern microservice design patterns with independent databases, RESTful communication between services, and an API Gateway for unified client access.

**Key Statistics:**
- Total Services: 12 microservices
- Port Range: 8000-8011
- Framework: Django 4.x + Django REST Framework
- Database: Per-service SQLite3

---

## 2. System Architecture Overview

```
                                    ┌─────────────────────┐
                                    │   API Gateway       │
                                    │   (Port: 8000)      │
                                    └──────────┬──────────┘
                                               │
         ┌──────────────┬───────────────┬──────┼──────┬──────────────┬──────────────┐
         │              │               │      │      │              │              │
         ▼              ▼               ▼      ▼      ▼              ▼              ▼
┌──────────────┐ ┌───────────┐ ┌───────────┐ ┌─────────┐ ┌──────────┐ ┌──────────────┐
│  Customer    │ │   Staff   │ │  Manager   │ │  Book   │ │  Catalog │ │    Cart      │
│  Service     │ │  Service  │ │  Service   │ │ Service │ │  Service │ │   Service    │
│  (8001)      │ │  (8002)   │ │  (8003)    │ │ (8004)  │ │  (8005)  │ │   (8006)     │
└──────────────┘ └───────────┘ └───────────┘ └─────────┘ └──────────┘ └──────────────┘
         │                                            │              │
         │                                            └──────┬───────┘
         │                                                   │
         ▼                                                   ▼
┌──────────────┐ ┌───────────┐ ┌───────────┐ ┌─────────┐ ┌──────────┐ ┌──────────────┐
│    Order     │ │   Pay     │ │   Ship    │ │ Comment │ │  AI      │ │              │
│   Service    │ │  Service  │ │  Service  │ │  Rate   │ │ Recom-   │ │              │
│   (8007)     │ │  (8008)   │ │  (8009)   │ │(8010)   │ │  mender  │ │              │
│              │ │           │ │           │ │         │ │ (8011)   │ │              │
└──────────────┘ └───────────┘ └───────────┘ └─────────┘ └──────────┘ └──────────────┘
```

---

## 3. Service Architecture Diagrams

### 3.1 API Gateway (Port: 8000)

**Purpose:** Main entry point for web client requests; aggregates backend services

**Tech Stack:** Django 4.x + Django REST Framework

**Responsibilities:**
- Render HTML templates for web UI
- Route requests to appropriate backend services
- Session management for authentication

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Home page with featured books |
| GET/POST | `/register/` | Customer registration |
| GET/POST | `/login/` | Customer login |
| GET | `/logout/` | Logout |
| GET/POST | `/employee/login/` | Employee login |
| GET | `/employee/dashboard/` | Employee dashboard |
| GET | `/employee/books/` | Book management (employee) |
| GET | `/employee/orders/` | Order management (employee) |
| GET | `/search/` | Book search |
| GET | `/book/<isbn>/` | Book details |
| GET | `/cart/` | View cart |
| POST | `/cart/add/<isbn>/` | Add to cart |
| POST | `/checkout/` | Place order |
| GET | `/orders/` | Order history |

---

### 3.2 Customer Service (Port: 8001)

**Purpose:** Customer account management, authentication, tier-based discount system

**Tech Stack:** Django 4.x + Django REST Framework

**Data Model:**

```
┌─────────────────┐       ┌─────────────────┐
│      User      │       │   Customer     │
│  (Django Auth) │──────<│                 │
│                 │ 1:1   │ - phone        │
└─────────────────┘       │ - address      │
                          │ - city         │
                          │ - postal_code  │
                          │ - country      │
                          │ - date_of_birth│
                          │ - total_spent  │
                          │ - current_tier │
                          └────────┬────────┘
                                   │
                          ┌────────▼────────┐
                          │  CustomerTier   │
                          │                 │
                          │ - tier_name     │
                          │ - min_total_    │
                          │   spent         │
                          │ - discount_    │
                          │   percent      │
                          └─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/customers/` | List all customers |
| POST | `/customers/` | Create new customer |
| GET | `/customers/<pk>/` | Get customer details |
| PUT | `/customers/<pk>/` | Update customer |
| DELETE | `/customers/<pk>/` | Delete customer |
| GET | `/customers/<pk>/tier/` | Get tier info |
| POST | `/customers/<pk>/update-total/` | Update total spent |
| POST | `/auth/customer/login/` | Customer login |
| POST | `/auth/employee/login/` | Employee login |
| GET/POST | `/tiers/` | List/Create tiers |

**Special Features:**
- Auto-creates cart in cart-service when new customer registers
- Automatic tier updates based on total spent

---

### 3.3 Staff Service (Port: 8002)

**Purpose:** Staff/employee management (separate from customers)

**Data Model:**

```
┌─────────────────┐       ┌─────────────────┐
│      User      │       │     Staff       │
│  (Django Auth) │──────<│                 │
│                 │ 1:1   │ - position     │
└─────────────────┘       │ - hire_date    │
                          │ - salary       │
                          │ - phone        │
                          └─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/employees/` | List all staff |
| POST | `/employees/` | Create staff |
| GET | `/employees/<pk>/` | Get staff details |
| POST | `/auth/employee/login/` | Staff login |

---

### 3.4 Manager Service (Port: 8003)

**Purpose:** Manager-level staff management with role-based access

**Data Model:**

```
┌─────────────────┐       ┌─────────────────┐
│      User      │       │    Manager      │
│  (Django Auth) │──────<│                 │
│                 │ 1:1   │ - role         │
                          │ - hire_date    │
                          │ - salary       │
                          │ - department   │
                          └─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/employees/` | List managers |
| POST | `/employees/` | Create manager |
| GET | `/employees/<pk>/` | Get manager |
| POST | `/auth/employee/login/` | Manager login |

---

### 3.5 Book Service (Port: 8004)

**Purpose:** Core book metadata management

**Data Model:**

```
┌────────────┐     ┌────────────┐     ┌────────────┐
│   Author   │     │  Publisher │     │  Category  │
├────────────┤     ├────────────┤     ├────────────┤
│ - name     │     │ - name     │     │ - name     │
│ - bio      │     │ - address  │     │ - desc     │
│ - birth_dt │     │ - phone    │     └────────────┘
│ - nation   │     │ - email    │
└────────────┘     └────────────┘     ┌────────────┐
                                     │  Language  │
┌────────────┐     ┌────────────┐     ├────────────┤
│BookFormat  │     │    Book    │     │ - name     │
├────────────┤     ├────────────┤     │ - code     │
│ - format   │     │ - isbn (PK)│────<└────────────┘
│ - desc     │     │ - title    │
└────────────┘     │ - price    │
                   │ - stock    │
                   │ - authors  │
                   │ - publisher│
                   │ - category │
                   └────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/authors/` | Author CRUD |
| GET/POST | `/publishers/` | Publisher CRUD |
| GET/POST | `/categories/` | Category CRUD |
| GET/POST | `/languages/` | Language CRUD |
| GET/POST | `/formats/` | Format CRUD |
| GET | `/books/` | List books (filterable) |
| POST | `/books/` | Create book |
| GET | `/books/<isbn>/` | Get book |
| PATCH | `/books/<isbn>/stock/` | Update stock |

---

### 3.6 Catalog Service (Port: 8005)

**Purpose:** Advanced book catalog with filtering, sorting, pagination

**Tech Stack:** Django 4.x + Django REST Framework + django_filters

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| CRUD | `/api/authors/` | Author management |
| CRUD | `/api/publishers/` | Publisher management |
| CRUD | `/api/categories/` | Category management |
| CRUD | `/api/languages/` | Language management |
| CRUD | `/api/formats/` | Format management |
| CRUD | `/api/books/` | Book management |
| GET | `/api/books/available/` | Available books only |
| GET | `/api/books/search/` | Advanced search |
| POST | `/api/books/<pk>/update_stock/` | Update stock |

---

### 3.7 Cart Service (Port: 8006)

**Purpose:** Shopping cart management per customer

**Data Model:**

```
┌────────────┐       ┌─────────────────┐
│    Cart    │ 1───* │   CartItem       │
├────────────┤       ├─────────────────┤
│ - customer │       │ - book_isbn      │
│ - created  │       │ - book_title     │
│ - updated  │       │ - book_price     │
└────────────┘       │ - quantity       │
                    └─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/carts/` | Create cart |
| GET | `/carts/<customer_id>/` | Get cart |
| DELETE | `/carts/<customer_id>/` | Clear cart |
| POST | `/carts/<customer_id>/items/` | Add item |
| PUT | `/carts/<customer_id>/items/<item_id>/` | Update quantity |
| DELETE | `/carts/<customer_id>/items/<item_id>/` | Remove item |

---

### 3.8 Order Service (Port: 8007)

**Purpose:** Order processing and management

**Data Model:**

```
┌────────────┐       ┌─────────────────┐
│    Order   │ 1───* │   OrderItem      │
├────────────┤       ├─────────────────┤
│ - customer │       │ - book_isbn      │
│ - status   │       │ - book_title     │
│ - total    │       │ - price          │
│ - discount │       │ - quantity       │
│ - shipping │       └─────────────────┘
└────────────┘
       │
       │ 1:1
       ▼
┌────────────┐
│  Shipment  │
├────────────┤
│ - tracking │
│ - carrier  │
│ - status   │
│ - dates    │
└────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/orders/` | List orders |
| POST | `/orders/` | Create order (from cart) |
| GET | `/orders/<pk>/` | Get order |
| PATCH | `/orders/<pk>/` | Update status |
| POST | `/shipments/` | Create shipment |
| GET | `/shipments/<pk>/` | Get shipment |

---

### 3.9 Pay Service (Port: 8008)

**Purpose:** Payment processing

**Data Model:**

```
┌─────────────────┐
│     Payment     │
├─────────────────┤
│ - order_id      │
│ - method        │
│ - amount        │
│ - status        │
│ - transaction_id│
└─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/payments/` | List payments |
| POST | `/payments/` | Create payment |
| GET | `/payments/<pk>/` | Get payment |
| PATCH | `/payments/<pk>/` | Update status |

---

### 3.10 Ship Service (Port: 8009)

**Purpose:** Advanced shipping tracking and management

**Data Model:**

```
┌─────────────────┐     ┌─────────────────┐
│ ShippingMethod  │     │    Shipment     │
├─────────────────┤     ├─────────────────┤
│ - name          │     │ - order_id      │
│ - price         │     │ - customer_id   │
│ - eta_days      │     │ - method        │
└─────────────────┘     │ - tracking#     │
                        │ - status        │
                        └────────┬────────┘
                                 │
                                 │ 1:*
                                 ▼
                        ┌─────────────────┐
                        │ShipmentUpdate   │
                        ├─────────────────┤
                        │ - status        │
                        │ - location      │
                        │ - message       │
                        │ - timestamp     │
                        └─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/shipping-methods/` | List shipping methods |
| GET | `/shipments/` | List shipments |
| POST | `/shipments/` | Create shipment |
| GET | `/shipments/<pk>/` | Get shipment |
| PUT | `/shipments/<pk>/` | Update shipment |
| PATCH | `/shipments/<id>/updates/` | Add tracking update |

---

### 3.11 Comment-Rate Service (Port: 8010)

**Purpose:** Book reviews and ratings

**Data Model:**

```
┌─────────────────┐
│     Review      │
├─────────────────┤
│ - book_isbn     │
│ - customer_id   │
│ - rating (1-5)  │
│ - comment       │
│ - review_date   │
└─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/reviews/` | List reviews |
| POST | `/reviews/` | Create/update review |
| DELETE | `/reviews/<pk>/` | Delete review |

---

### 3.12 Recommender AI Service (Port: 8011)

**Purpose:** AI-based book recommendations

**Data Model:**

```
┌─────────────────┐     ┌─────────────────┐
│UserPreference   │     │BookInteraction  │
├─────────────────┤     ├─────────────────┤
│ - customer_id   │     │ - customer_id   │
│ - category     │     │ - book_isbn     │
│ - score (0-1)  │     │ - type          │
│                │     │ - rating        │
└─────────────────┘     └─────────────────┘

┌─────────────────┐
│  Recommendation │
├─────────────────┤
│ - customer_id   │
│ - book_isbn     │
│ - score (0-1)   │
│ - reason        │
│ - is_active     │
└─────────────────┘
```

**API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/preferences/` | User preferences |
| GET/POST | `/interactions/` | Book interactions |
| GET/POST | `/recommendations/` | Recommendations |
| GET | `/recommendations/<customer_id>/` | Get personalized recs |

---

## 4. API Documentation Summary

### 4.1 Customer Service Endpoints

| Method | Endpoint | Request Body | Response |
|--------|----------|--------------|----------|
| POST | `/customers/` | username, email, password, first_name, last_name, phone, address, city, postal_code, country, date_of_birth | Created customer |
| GET | `/customers/` | - | Array of customers |
| GET | `/customers/<pk>/` | - | Customer object |
| PUT | `/customers/<pk>/` | Partial data | Updated customer |
| DELETE | `/customers/<pk>/` | - | 204 No Content |
| GET | `/customers/<pk>/tier/` | - | Tier info |
| POST | `/customers/<pk>/update-total/` | amount | Updated tier |
| POST | `/auth/customer/login/` | username, password | Auth token |
| GET/POST | `/tiers/` | tier_name, min_total_spent, discount_percent | Tier object |

### 4.2 Book Service Endpoints

| Method | Endpoint | Request Body | Response |
|--------|----------|--------------|----------|
| POST | `/books/` | isbn, title, description, price, stock_quantity, author_ids, publisher_id, category_ids, language_id, format_id | Created book |
| GET | `/books/` | - | Array of books |
| GET | `/books/<isbn>/` | - | Book object |
| PATCH | `/books/<isbn>/stock/` | delta (positive/negative) | Updated stock |

### 4.3 Cart Service Endpoints

| Method | Endpoint | Request Body | Response |
|--------|----------|--------------|----------|
| POST | `/carts/` | customer_id | Created cart |
| GET | `/carts/<customer_id>/` | - | Cart with items |
| POST | `/carts/<customer_id>/items/` | book_isbn, quantity | Cart item |
| PUT | `/carts/<customer_id>/items/<item_id>/` | quantity | Updated item |
| DELETE | `/carts/<customer_id>/items/<item_id>/` | - | 204 No Content |

### 4.4 Order Service Endpoints

| Method | Endpoint | Request Body | Response |
|--------|----------|--------------|----------|
| POST | `/orders/` | customer_id, shipping_address, city, postal_code, country, notes, payment_method, original_total, discount_percent, discount_amount | Created order |
| GET | `/orders/` | - | Array of orders |
| GET | `/orders/<pk>/` | - | Order with items |
| PATCH | `/orders/<pk>/` | status | Updated order |

---

## 5. Service Dependencies

### 5.1 Communication Flow

```
┌──────────────┐
│   API        │──> Customer ─────────> Cart ─────────> Book
│   Gateway    │──> Staff                          (validate)
│   (8000)     │──> Manager
│              │──> Order ──────> Cart ──────> Book ──> Customer
│              │        │          │              (update stock)
│              │        │          └─────────────> Catalog
│              │        │
│              │        └──────────> Payment ──────> Order
│              │        │
│              │        └──────────> Shipment ─────> Order
│              │
│              └────────────> Review ──────────────> Book
│              └────────────> Recommender ────────> Customer
│                                                        │
│                                                        └────> Book
```

### 5.2 Service URLs Configuration

| Service | Environment Variable | Default |
|---------|----------------------|---------|
| customer-service | CUSTOMER_SERVICE_URL | http://localhost:8001 |
| staff-service | STAFF_SERVICE_URL | http://localhost:8002 |
| manager-service | MANAGER_SERVICE_URL | http://localhost:8003 |
| book-service | BOOK_SERVICE_URL | http://localhost:8004 |
| catalog-service | CATALOG_SERVICE_URL | http://localhost:8005 |
| cart-service | CART_SERVICE_URL | http://localhost:8006 |
| order-service | ORDER_SERVICE_URL | http://localhost:8007 |
| pay-service | PAY_SERVICE_URL | http://localhost:8008 |
| ship-service | SHIP_SERVICE_URL | http://localhost:8009 |
| comment-rate-service | REVIEW_SERVICE_URL | http://localhost:8010 |
| recommender-ai-service | RECOMMENDER_AI_SERVICE_URL | http://localhost:8011 |

---

## 6. Tech Stack

### 6.1 Technology Summary

| Component | Technology |
|-----------|------------|
| Framework | Django 4.x |
| REST API | Django REST Framework |
| Database | SQLite3 (per-service) |
| Communication | HTTP/REST (requests library) |
| API Gateway | Django (custom) |
| Filters | django_filters (catalog-service) |

### 6.2 Docker Configuration

All services run in Docker containers with:
- SQLite3 databases mounted via volumes
- Environment variables for service URLs
- Port mappings: 8000-8011

---

## 7. Conclusion

This microservice architecture provides:

1. **Scalability**: Each service can be scaled independently
2. **Maintainability**: Clear separation of concerns
3. **Flexibility**: Services can be updated/modified without affecting others
4. **Reliability**: Failure in one service doesn't crash the entire system

**Areas for Future Enhancement:**
- Implement actual AI algorithms in recommender-ai-service
- Add message queue (RabbitMQ/Kafka) for async communication
- Implement API rate limiting and caching
- Add centralized logging and monitoring
- Consider moving to PostgreSQL for production
