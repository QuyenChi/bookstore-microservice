---
phase: requirements
title: Service Decomposition — Tách service theo Single Responsibility
description: Tách các service đang làm quá nhiều việc thành các service nhỏ hơn, đúng với nguyên lý microservice
---

# Requirements & Problem Understanding

## Problem Statement

Hiện tại project có 4 business services nhưng một số service vi phạm nguyên lý Single Responsibility:

- **book-service** làm 3 việc độc lập: (1) catalog sách/tác giả/thể loại, (2) quản lý tồn kho/nhà cung cấp, (3) đánh giá sách
- **order-service** làm 3 việc độc lập: (1) đơn hàng, (2) thanh toán, (3) vận chuyển

Hậu quả:
- Thay đổi logic inventory phải redeploy toàn bộ book-service (ảnh hưởng catalog)
- Thay đổi payment gateway phải redeploy order-service (ảnh hưởng order management)
- Khó scale riêng từng chức năng (vd: review có traffic cao nhưng buộc scale cùng catalog)

## Goals & Objectives

**Primary goals:**
- Tách `book-service` thành: `book-service` (catalog) + `inventory-service` + `review-service`
- Tách `order-service` thành: `order-service` (orders) + `payment-service`
- Mỗi service chỉ có 1 domain rõ ràng

**Non-goals:**
- Không tách `customer-service` (Customer + Employee đủ liên quan về auth domain)
- Không thêm tính năng mới — chỉ restructure
- Không đổi database engine (vẫn SQLite cho đơn giản)

## User Stories & Use Cases

- Là developer, tôi muốn thay đổi logic inventory mà không cần build lại catalog service
- Là developer, tôi muốn scale review-service riêng khi có sự kiện tăng review đột biến
- Là developer, tôi muốn thay đổi payment method mà không ảnh hưởng order flow

## Success Criteria

- [ ] 7 services chạy được qua `docker-compose up --build`
- [ ] Luồng đặt hàng end-to-end vẫn hoạt động sau khi tách
- [ ] Mỗi service chỉ quản lý models thuộc domain của mình
- [ ] API gateway cập nhật đúng URL cho từng service mới

## Constraints & Assumptions

- Giữ nguyên Django + DRF stack cho tất cả service
- Giữ SQLite (không migrate sang PostgreSQL)
- Seed data cũng cần chia theo service mới
- `order-service` khi tạo order vẫn cần gọi `payment-service` để tạo payment

## Questions & Open Items

- shipping-service có nên tách khỏi order-service không?
  → **Quyết định: KHÔNG** — Shipment quá gắn với Order lifecycle, tách ra chỉ làm phức tạp không cần thiết. Payment thì khác vì có thể có nhiều payment per order trong tương lai.
