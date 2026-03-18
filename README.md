# Bookstore Microservice

Hệ thống bán sách trực tuyến xây dựng theo kiến trúc **Microservices** với Django REST Framework. Giao diện web được phục vụ qua **API Gateway**, thỏa mãn yêu cầu đặc tả với 12 services độc lập.

---

## Kiến trúc hệ thống

```
Trình duyệt
    │
    ▼
API Gateway (port 8000)                           ← Giao diện web, điều phối request
    ├──► Customer Service    (port 8001)          ← Đăng ký, đăng nhập khách hàng  
    ├──► Staff Service       (port 8002)          ← Quản lý nhân viên (sales, cashier, inventory)
    ├──► Manager Service     (port 8003)          ← Quản lý cấp quản lý
    ├──► Book Service        (port 8004)          ← Quản lý sách, tác giả, thể loại (+ catalog)
    ├──► Catalog Service     (port 8005)          ← Catalog riêng
    ├──► Cart Service        (port 8006)          ← Giỏ hàng
    ├──► Order Service       (port 8007)          ← Đơn hàng 
    ├──► Pay Service         (port 8008)          ← Thanh toán
    ├──► Ship Service        (port 8009)          ← Vận chuyển
    ├──► Comment Rate Service(port 8010)          ← Đánh giá, bình luận
    └──► Recommender AI      (port 8011)          ← Gợi ý sách thông minh
```

**12 services thỏa mãn yêu cầu đặc tả:**
1. **staff-service** - Quản lý nhân viên (sales staff, cashier, inventory)
2. **manager-service** - Quản lý cấp quản lý 
3. **customer-service** - Quản lý khách hàng (auto-create cart)
4. **book-service** - Quản lý sách
5. **catalog-service** - Catalog sách
6. **cart-service** - Giỏ hàng
7. **order-service** - Đơn hàng
8. **ship-service** - Vận chuyển
9. **pay-service** - Thanh toán  
10. **comment-rate-service** - Đánh giá & bình luận
11. **recommender-ai-service** - Gợi ý AI
12. **api-gateway** - Gateway & Web UI

Mỗi service dùng **SQLite** riêng, giao tiếp nội bộ qua **HTTP REST**. Tất cả được đóng gói bằng **Docker**.

---

## Yêu cầu cài đặt

| Công cụ | Phiên bản tối thiểu | Link tải |
|---|---|---|
| Docker Desktop | 4.x trở lên | https://www.docker.com/products/docker-desktop/ |
| Docker Compose | Đi kèm Docker Desktop | — |

> **Kiểm tra Docker đã cài chưa:**
> ```bash
> docker --version
> docker compose version
> ```

---

## Cách chạy project

### 1. Di chuyển vào thư mục gốc

```bash
cd c:\bookstore-microservice
```

### 2. Build và khởi động toàn bộ hệ thống

```bash
docker compose up --build
```

> Lần đầu chạy sẽ mất vài phút để build image và migrate database.

### 3. Truy cập ứng dụng

Mở trình duyệt và vào: **http://localhost:8000**

| Chức năng | URL |
|---|---|
| Trang chủ (khách hàng) | http://localhost:8000 |
| Đăng ký khách hàng | http://localhost:8000/register/ |
| Đăng nhập khách hàng | http://localhost:8000/login/ |
| Dashboard nhân viên | http://localhost:8000/employee/dashboard/ |
| Đăng nhập nhân viên | http://localhost:8000/employee/login/ |

### 4. Kiểm tra các service

Các URL gốc kiểu `http://localhost:PORT` thường trả `404` vì đa số service chỉ expose API ở path cụ thể, không có trang chủ riêng.

| Service | Host URL | Endpoint kiểm tra gợi ý | Trạng thái hiện tại |
|---|---|---|---|
| Customer Service | http://localhost:8001 | http://localhost:8001/customers/ | OK |
| Staff Service | http://localhost:8002 | http://localhost:8002/employees/ | OK |
| Manager Service | http://localhost:8003 | http://localhost:8003/employees/ | OK |
| Book Service | http://localhost:8004 | http://localhost:8004/books/ | OK |
| Catalog Service | http://localhost:8005 | http://localhost:8005/api/books/ | OK |
| Cart Service | http://localhost:8006 | http://localhost:8006/carts/ | OK |
| Order Service | http://localhost:8007 | http://localhost:8007/orders/ | OK |
| Pay Service | http://localhost:8008 | http://localhost:8008/payments/ | OK |
| Ship Service | http://localhost:8009 | http://localhost:8009/shipping-methods/ | OK |
| Comment Rate Service | http://localhost:8010 | http://localhost:8010/reviews/ | OK |
| Recommender AI | http://localhost:8011 | http://localhost:8011/recommendations/ | OK |

---

## Các lệnh Docker hữu ích

### Chạy ở chế độ nền (không chiếm terminal)
```bash
docker compose up --build -d
```

### Xem log của toàn bộ hệ thống
```bash
docker compose logs -f
```

### Xem log của một service cụ thể
```bash
docker compose logs -f api-gateway
docker compose logs -f book-service
docker compose logs -f customer-service
docker compose logs -f cart-service
docker compose logs -f order-service
```

### Dừng tất cả service
```bash
docker compose down
```

### Dừng và xóa toàn bộ dữ liệu (reset sạch)
```bash
docker compose down -v --rmi all
```

### Rebuild lại một service cụ thể
```bash
docker compose up --build book-service
```

### Vào terminal của một container
```bash
docker compose exec api-gateway bash
docker compose exec book-service bash
```

---

## Chạy không dùng Docker (chạy thủ công từng service)

Yêu cầu: **Python 3.11+** đã cài sẵn.

### Bước 1 — Tạo virtual environment (làm 1 lần)

```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate   # Linux/Mac
```

### Bước 2 — Chạy từng service (mỗi service 1 terminal riêng)

> **Quan trọng**: Các service cần biến môi trường để giao tiếp với nhau.

**Terminal 1 — Customer Service (port 8001)**
```bash
cd customer-service
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver 8001
```

**Terminal 2 — Book Service (port 8004)**
```bash
cd book-service
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver 8004
```

**Terminal 3 — Catalog Service (port 8005)**
```bash
cd catalog-service
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver 8005
```

**Terminal 4 — Cart Service (port 8006)**
```bash
cd cart-service
pip install -r requirements.txt
python manage.py migrate
set BOOK_SERVICE_URL=http://localhost:8004   # Windows
# export BOOK_SERVICE_URL=http://localhost:8004  # Linux/Mac
python manage.py runserver 8006
```

**Terminal 5 — Order Service (port 8007)**
```bash
cd order-service
pip install -r requirements.txt
python manage.py migrate
set BOOK_SERVICE_URL=http://localhost:8004   # Windows
set CART_SERVICE_URL=http://localhost:8006
set CUSTOMER_SERVICE_URL=http://localhost:8001
set PAY_SERVICE_URL=http://localhost:8008
set SHIP_SERVICE_URL=http://localhost:8009
python manage.py runserver 8007
```

**Terminal 6 — API Gateway (port 8000)**
```bash
cd api-gateway
pip install -r requirements.txt
python manage.py migrate
set CUSTOMER_SERVICE_URL=http://localhost:8001  # Windows
set BOOK_SERVICE_URL=http://localhost:8004
set CATALOG_SERVICE_URL=http://localhost:8005
set CART_SERVICE_URL=http://localhost:8006
set ORDER_SERVICE_URL=http://localhost:8007
set PAYMENT_SERVICE_URL=http://localhost:8008
set SHIP_SERVICE_URL=http://localhost:8009
set REVIEW_SERVICE_URL=http://localhost:8010
set RECOMMENDER_AI_SERVICE_URL=http://localhost:8011
python manage.py runserver 8000
```

---

## Cấu trúc thư mục

```
bookstore-microservice/
├── docker-compose.yml          # Orchestration toàn bộ hệ thống
├── api-gateway/                # Cổng vào, render giao diện web (port 8000)
│   ├── gateway/views.py        # Tất cả view của web
│   ├── templates/bookstore/    # HTML templates
│   └── static/bookstore/       # CSS, JS
├── customer-service/           # Quản lý khách hàng (port 8001)
├── staff-service/              # Quản lý nhân viên (port 8002)
├── manager-service/            # Quản lý quản lý (port 8003)
├── book-service/               # Quản lý sách (port 8004)
├── catalog-service/            # Catalog riêng (port 8005)
├── cart-service/               # Quản lý giỏ hàng (port 8006)
├── order-service/              # Quản lý đơn hàng (port 8007)
├── pay-service/                # Thanh toán (port 8008)
├── ship-service/               # Vận chuyển (port 8009)
├── comment-rate-service/       # Đánh giá (port 8010)
└── recommender-ai-service/     # Gợi ý AI (port 8011)
```

---

## Dữ liệu mẫu (Seed Data)

Khi container khởi động, mỗi service sẽ tự chạy `migrate` và `seed_data` nếu service đó có lệnh seed.

> **Lưu ý**: Seed data hiện được nạp tự động cho các service như Catalog, Book, Customer, Staff, Manager, Ship, Pay, Comment Rate và Recommender AI.

### Tài khoản có sẵn

| Loại | Username | Password | Service | Ghi chú |
|---|---|---|---|---|
| **Quản lý** | `manager1` | `password123` | Manager Service | General Manager |
| **Quản lý** | `manager2` | `password123` | Manager Service | Sales Manager |
| **Nhân viên** | `nhanvien1` | `password123` | Customer Service | Manager |
| **Nhân viên** | `nhanvien2` | `password123` | Customer Service | Sales |
| **Khách hàng** | `khachhang1` | `password123` | Customer Service | Hà Nội |
| **Khách hàng** | `khachhang2` | `password123` | Customer Service | TP.HCM |
| **Khách hàng** | `khachhang3` | `password123` | Customer Service | Đà Nẵng |
| **Admin** | `admin` | `admin123` | Customer Service | Django Admin |

### Sách mẫu được tạo sẵn (12 cuốn)

| # | ISBN | Tên sách | Tác giả | Thể loại | Giá | Tồn kho |
|---|---|---|---|---|---|---|
| 1 | 9786041172067 | Tôi thấy hoa vàng trên cỏ xanh | Nguyễn Nhật Ánh | Văn học, Thiếu nhi | 88.000 ₫ | 50 |
| 2 | 9786041093041 | Cho tôi xin một vé đi tuổi thơ | Nguyễn Nhật Ánh | Văn học, Thiếu nhi | 75.000 ₫ | 35 |
| 3 | 9786043282801 | Mắt biếc | Nguyễn Nhật Ánh | Văn học | 85.000 ₫ | 55 |
| 4 | 9786041145672 | Chí Phèo | Nam Cao | Văn học | 65.000 ₫ | 40 |
| 5 | 9786041058019 | Dế Mèn Phiêu Lưu Ký | Tô Hoài | Văn học, Thiếu nhi | 72.000 ₫ | 60 |
| 6 | 9786045841464 | Đắc nhân tâm | Dale Carnegie | Kỹ năng sống | 115.000 ₫ | 100 |
| 7 | 9786045840337 | Nghĩ giàu và làm giàu | Napoleon Hill | Kỹ năng sống, Kinh tế | 105.000 ₫ | 80 |
| 8 | 9786045841495 | Cha giàu cha nghèo | Robert T. Kiyosaki | Kinh tế, Kỹ năng sống | 125.000 ₫ | 90 |
| 9 | 9786041162297 | Sapiens: Lược sử loài người | Yuval Noah Harari | Lịch sử, KH-CN | 189.000 ₫ | 45 |
| 10 | 9786041147591 | Homo Deus: Lược sử tương lai | Yuval Noah Harari | Lịch sử, KH-CN | 179.000 ₫ | 30 |
| 11 | 9786041172678 | Cà phê cùng Tony | Dale Carnegie | Kỹ năng sống | 95.000 ₫ | 70 |
| 12 | 9786041198302 | Lịch sử Việt Nam bằng tranh - Trọn bộ | Tô Hoài | Lịch sử, Thiếu nhi | 450.000 ₫ | 20 |

### Dữ liệu phụ được tạo kèm

| Loại | Danh sách |
|---|---|
| **Tác giả (8)** | Nguyễn Nhật Ánh, Nam Cao, Tô Hoài, Dale Carnegie, Napoleon Hill, Robert T. Kiyosaki, Yuval Noah Harari, Ngô Bảo Châu |
| **Thể loại (6)** | Văn học, Kinh tế, Kỹ năng sống, Khoa học - Công nghệ, Lịch sử, Thiếu nhi |
| **Nhà xuất bản (5)** | NXB Trẻ, NXB Kim Đồng, NXB Tổng hợp TP.HCM, Alpha Books, First News - Trí Việt |
| **Ngôn ngữ (2)** | Tiếng Việt, English |
| **Định dạng (3)** | Paperback (bìa mềm), Hardcover (bìa cứng), E-book |
| **Nhà cung cấp (2)** | FAHASA, Nhã Nam |

### Chạy seed thủ công (nếu cần)

```bash
# Seed dữ liệu cho từng service
docker compose exec catalog-service python manage.py seed_data
docker compose exec book-service python manage.py seed_data
docker compose exec customer-service python manage.py seed_data  # Bao gồm tài khoản khách hàng và nhân viên
docker compose exec staff-service python manage.py seed_data
docker compose exec manager-service python manage.py seed_data
docker compose exec ship-service python manage.py seed_data
docker compose exec pay-service python manage.py seed_data
docker compose exec comment-rate-service python manage.py seed_data
docker compose exec recommender-ai-service python manage.py seed_data
```

> **Lưu ý**: Lệnh seed có thể chạy nhiều lần an toàn — không tạo trùng dữ liệu đã có.

---

## Chức năng đã triển khai (Functional Requirements)

### ✅ Yêu cầu bắt buộc:
1. **Đăng ký khách hàng** - Tự động tạo giỏ hàng khi đăng ký
2. **Nhân viên quản lý sách** - Staff và Manager có thể quản lý sách
3. **Giỏ hàng** - Thêm, xem, cập nhật sách trong giỏ
4. **Đặt hàng** - Tạo đơn hàng, kích hoạt thanh toán và vận chuyển
5. **Đánh giá sách** - Khách hàng có thể rate và comment sách

### ✅ Kỹ thuật:
- Django REST Framework
- REST inter-service calls (HTTP)
- Docker Compose
- Database riêng cho mỗi service (SQLite)

---

## Xử lý lỗi thường gặp

### Lỗi port đã bị chiếm
```
Error: port is already allocated
```
Kiểm tra và dừng ứng dụng đang dùng port 8000–8004, hoặc đổi port trong `docker-compose.yml`.

### Lỗi Docker daemon chưa chạy
```
Error: Cannot connect to the Docker daemon
```
Mở **Docker Desktop** và chờ nó khởi động hoàn toàn rồi thử lại.

### Service không kết nối được nhau
Đảm bảo chạy bằng `docker compose up` để các service dùng tên container làm hostname (ví dụ `http://book-service:8000`). Nếu chạy thủ công, phải set đúng biến môi trường như hướng dẫn ở trên.

### Lỗi database migration
Nếu gặp lỗi `no such table`, hãy chạy migrate cho service đó:
```bash
docker compose exec <service-name> python manage.py migrate
```

### Lỗi migrations folder
Nếu gặp lỗi `No migrations to apply` nhưng bảng chưa được tạo, cần tạo migrations:
```bash
docker compose exec <service-name> python manage.py makemigrations
docker compose exec <service-name> python manage.py migrate
```
