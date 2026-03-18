---
phase: design
title: Service Decomposition — System Design
description: Kiến trúc sau khi tách service
---

# System Design & Architecture

## Architecture Overview

```mermaid
graph TD
    Browser -->|HTTP| GW[api-gateway :8000]

    GW -->|auth, users| CS[customer-service :8001]
    GW -->|catalog| BS[book-service :8002]
    GW -->|cart| CRT[cart-service :8003]
    GW -->|orders| OS[order-service :8004]
    GW -->|inventory| IS[inventory-service :8005]
    GW -->|reviews| RS[review-service :8006]
    GW -->|payments| PS[payment-service :8007]

    CRT -->|validate book| BS
    OS -->|create payment| PS
    OS -->|update stock| IS
    OS -->|fetch cart| CRT
    BS -->|get stock| IS
    BS -->|get reviews| RS
```

## Data Models — Phân chia sau khi tách

### book-service (giữ nguyên port 8002) — CATALOG
- `Author`, `Publisher`, `Category`, `Language`, `BookFormat`, `Book`
- **Xóa khỏi book-service:** `Supplier`, `Inventory`, `BookSupplier`, `Review`

### inventory-service (mới — port 8005) — INVENTORY
- `Supplier` — nhà cung cấp
- `Inventory` — tồn kho (book_isbn thay vì FK)
- `BookSupplier` — quan hệ sách-nhà cung cấp

### review-service (mới — port 8006) — REVIEWS
- `Review` — customer_id + book_isbn + rating + comment

### payment-service (mới — port 8007) — PAYMENTS
- `Payment` — order_id + method + amount + status
- **Xóa khỏi order-service:** `Payment` model

### order-service (giữ nguyên port 8004) — ORDERS
- `Order`, `OrderItem`, `Shipment`
- **Xóa khỏi order-service:** `Payment` model

## API Design

### inventory-service endpoints
```
GET  /inventory/                    — list all
GET  /inventory/{isbn}/             — get stock for book
POST /inventory/                    — create entry
PATCH /inventory/{isbn}/stock/      — adjust stock (delta)
GET  /suppliers/                    — list suppliers
POST /suppliers/                    — create supplier
```

### review-service endpoints
```
GET  /reviews/?book_isbn={isbn}     — reviews for a book
POST /reviews/                      — create review
DELETE /reviews/{id}/               — delete review
```

### payment-service endpoints
```
GET  /payments/?order_id={id}       — get payment for order
POST /payments/                     — create payment
PATCH /payments/{id}/status/        — update status
```

## Design Decisions

| Quyết định | Lý do |
|---|---|
| inventory-service dùng `book_isbn` (CharField) thay vì FK | Không có cross-service FK |
| review-service dùng `book_isbn` + `customer_id` | Tương tự — ID only, không FK |
| payment-service dùng `order_id` (IntField) | Không FK sang order-service |
| Shipment GIỮ trong order-service | Shipment lifecycle gắn với Order, tách ra tạo overhead không cần thiết |
| shipping-service KHÔNG tách | Không đủ domain độc lập để justify thêm 1 service |

## Non-Functional Requirements

- Mỗi service phải có health check riêng
- Khi inventory-service down: book-service vẫn trả về catalog (stock = 0 hoặc None)
- Khi review-service down: book detail vẫn load được (reviews = [])
- Khi payment-service down: checkout trả lỗi rõ ràng (không silently fail)
