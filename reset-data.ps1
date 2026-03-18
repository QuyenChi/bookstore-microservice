# reset-data.ps1
# Chạy script này khi cần reset và seed lại toàn bộ dữ liệu
# Yêu cầu: Docker Desktop đang chạy và các container đã được start
#
# Cách dùng:
#   .\reset-data.ps1

Write-Host "=== RESET DU LIEU BOOKSTORE ===" -ForegroundColor Cyan

# --- Catalog Service ---
Write-Host "`n[1/9] Catalog Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec catalog-service python manage.py makemigrations app --no-input
docker-compose exec catalog-service python manage.py migrate --no-input
docker-compose exec catalog-service python manage.py seed_data

# --- Book Service ---
Write-Host "`n[2/9] Book Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec book-service python manage.py makemigrations app --no-input
docker-compose exec book-service python manage.py migrate --no-input
docker-compose exec book-service python manage.py seed_data

# --- Customer Service ---
Write-Host "`n[3/9] Customer Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec customer-service python manage.py makemigrations app --no-input
docker-compose exec customer-service python manage.py migrate --no-input
docker-compose exec customer-service python manage.py seed_data

# --- Staff Service ---
Write-Host "`n[4/9] Staff Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec staff-service python manage.py makemigrations app --no-input
docker-compose exec staff-service python manage.py migrate --no-input
docker-compose exec staff-service python manage.py seed_data

# --- Manager Service ---
Write-Host "`n[5/9] Manager Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec manager-service python manage.py makemigrations app --no-input
docker-compose exec manager-service python manage.py migrate --no-input
docker-compose exec manager-service python manage.py seed_data

# --- Cart Service ---
Write-Host "`n[6/9] Cart Service - migrate..." -ForegroundColor Yellow
docker-compose exec cart-service python manage.py makemigrations app --no-input
docker-compose exec cart-service python manage.py migrate --no-input

# --- Order Service ---
Write-Host "`n[7/9] Order Service - migrate..." -ForegroundColor Yellow
docker-compose exec order-service python manage.py makemigrations app --no-input
docker-compose exec order-service python manage.py migrate --no-input

# --- Ship Service ---
Write-Host "`n[8/9] Ship Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec ship-service python manage.py makemigrations app --no-input
docker-compose exec ship-service python manage.py migrate --no-input
docker-compose exec ship-service python manage.py seed_data

# --- Comment Rate / Pay / Recommender Service ---
Write-Host "`n[9/9] Comment Rate + Pay + Recommender Service - migrate + seed..." -ForegroundColor Yellow
docker-compose exec comment-rate-service python manage.py makemigrations app --no-input
docker-compose exec comment-rate-service python manage.py migrate --no-input
docker-compose exec comment-rate-service python manage.py seed_data
docker-compose exec pay-service python manage.py makemigrations app --no-input
docker-compose exec pay-service python manage.py migrate --no-input
docker-compose exec pay-service python manage.py seed_data
docker-compose exec recommender-ai-service python manage.py makemigrations app --no-input
docker-compose exec recommender-ai-service python manage.py migrate --no-input
docker-compose exec recommender-ai-service python manage.py seed_data

# --- API Gateway ---
docker-compose exec api-gateway python manage.py migrate --no-input

Write-Host "`n=== XONG! Truy cap http://localhost:8000 ===" -ForegroundColor Green
