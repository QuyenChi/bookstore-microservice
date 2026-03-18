---
phase: testing
title: Service Decomposition — Testing Strategy
description: Kiểm thử sau khi tách service
---

# Testing Strategy

## End-to-End Test Scenarios

- [ ] Đặt hàng thành công: cart → checkout → order + payment created
- [ ] Tồn kho giảm sau khi đặt hàng (inventory-service)
- [ ] Review sách hiển thị đúng (review-service)
- [ ] Trang chi tiết sách load được khi review-service down (graceful degradation)
- [ ] Nhân viên tạo vận đơn và cập nhật trạng thái
- [ ] Xem lịch sử đơn hàng

## Smoke Tests sau khi docker-compose up

```bash
# Kiểm tra tất cả service đang chạy
curl http://localhost:8001/customers/       # customer-service
curl http://localhost:8002/books/           # book-service (catalog only)
curl http://localhost:8003/carts/           # cart-service
curl http://localhost:8004/orders/          # order-service
curl http://localhost:8005/inventory/       # inventory-service (NEW)
curl http://localhost:8006/reviews/         # review-service (NEW)
curl http://localhost:8007/payments/        # payment-service (NEW)
```

## Manual Testing Checklist

- [ ] Trang chủ hiển thị sách
- [ ] Tìm kiếm sách theo thể loại
- [ ] Xem chi tiết sách (có rating, stock)
- [ ] Thêm vào giỏ hàng
- [ ] Đặt hàng
- [ ] Nhân viên xem dashboard
- [ ] Nhân viên tạo vận đơn
