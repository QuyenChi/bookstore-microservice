---
phase: implementation
title: Service Decomposition — Implementation Guide
description: Hướng dẫn kỹ thuật để tách service
---

# Implementation Guide

## Code Structure cho mỗi service mới

```
{service-name}/
├── Dockerfile
├── manage.py
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   ├── views.py
│   └── management/
│       ├── __init__.py
│       └── commands/
│           ├── __init__.py
│           └── seed_data.py
└── {service_name}/
    ├── __init__.py
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

## Integration Points

### inventory-service ← order-service
```python
# order-service/app/views.py
def update_book_stock(isbn, delta):
    requests.patch(f"{settings.INVENTORY_SERVICE_URL}/inventory/{isbn}/stock/",
                   json={'delta': delta}, timeout=5)
```

### review-service ← api-gateway
```python
# api-gateway/gateway/views.py
reviews = service_get(f"{REVIEW_SVC}/reviews/?book_isbn={isbn}") or []
service_post(f"{REVIEW_SVC}/reviews/", json={...})
```

### payment-service ← order-service
```python
# order-service/app/views.py
def create_payment(order_id, method, amount):
    return requests.post(f"{settings.PAYMENT_SERVICE_URL}/payments/",
                         json={'order_id': order_id, 'method': method, 'amount': str(amount)})
```

## Error Handling

- Tất cả cross-service calls phải có `timeout=5`
- inventory-service down → trả về `{'stock': None}` không crash
- review-service down → trả về `[]` không crash
- payment-service down → raise lỗi 503, rollback order

## Security Notes

- Tất cả service chỉ expose port nội bộ trong Docker network (trừ api-gateway expose ra host)
- Không có auth giữa internal services (trusted network)
