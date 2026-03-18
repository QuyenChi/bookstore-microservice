---
phase: planning
title: Service Decomposition — Task Breakdown
description: Kế hoạch triển khai tách service
---

# Project Planning & Task Breakdown

## Milestones

- [ ] Milestone 1: inventory-service hoạt động độc lập
- [ ] Milestone 2: review-service hoạt động độc lập
- [ ] Milestone 3: payment-service hoạt động độc lập
- [ ] Milestone 4: Tích hợp đầy đủ + luồng end-to-end pass

## Task Breakdown

### Phase 1: inventory-service
- [ ] 1.1 Tạo thư mục `inventory-service/` với cấu trúc Django chuẩn
- [ ] 1.2 Định nghĩa models: `Supplier`, `Inventory`, `BookSupplier`
- [ ] 1.3 Tạo serializers + views + urls
- [ ] 1.4 Tạo management command `seed_data`
- [ ] 1.5 Viết Dockerfile + thêm vào docker-compose
- [ ] 1.6 Xóa `Supplier`, `Inventory`, `BookSupplier` khỏi book-service
- [ ] 1.7 book-service: đổi endpoint `/books/{isbn}/stock/` → gọi inventory-service
- [ ] 1.8 order-service: đổi `update_book_stock()` → gọi inventory-service

### Phase 2: review-service
- [ ] 2.1 Tạo thư mục `review-service/` với cấu trúc Django chuẩn
- [ ] 2.2 Định nghĩa model: `Review`
- [ ] 2.3 Tạo serializers + views + urls
- [ ] 2.4 Viết Dockerfile + thêm vào docker-compose
- [ ] 2.5 Xóa `Review` model khỏi book-service
- [ ] 2.6 api-gateway: cập nhật review endpoints → gọi review-service

### Phase 3: payment-service
- [ ] 3.1 Tạo thư mục `payment-service/` với cấu trúc Django chuẩn
- [ ] 3.2 Định nghĩa model: `Payment`
- [ ] 3.3 Tạo serializers + views + urls
- [ ] 3.4 Viết Dockerfile + thêm vào docker-compose
- [ ] 3.5 Xóa `Payment` model khỏi order-service
- [ ] 3.6 order-service: tạo payment → gọi payment-service

### Phase 4: Cập nhật api-gateway + docker-compose
- [ ] 4.1 Thêm env vars: `INVENTORY_SERVICE_URL`, `REVIEW_SERVICE_URL`, `PAYMENT_SERVICE_URL`
- [ ] 4.2 api-gateway views: cập nhật tất cả calls liên quan
- [ ] 4.3 Cập nhật README

## Dependencies

```
Phase 1 (inventory) → không phụ thuộc service khác
Phase 2 (review)    → không phụ thuộc service khác
Phase 3 (payment)   → phụ thuộc Phase 1 hoàn thành (order-service cần inventory)
Phase 4 (gateway)   → phụ thuộc Phase 1, 2, 3
```

## Risks & Mitigation

| Risk | Mitigation |
|---|---|
| book-service mất stock endpoint sau khi xóa Inventory | Thêm proxy call sang inventory-service trước khi xóa model |
| order-service tạo payment fail → order bị orphan | Wrap trong try/except, rollback order nếu payment fail |
| Seed data bị mất khi xóa models | Chuyển seed data inventory sang inventory-service trước |
