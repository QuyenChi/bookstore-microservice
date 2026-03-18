#!/bin/bash
set -e

echo "Running migrations..."
python manage.py makemigrations app --no-input
python manage.py migrate --no-input

echo "Seeding data..."
python manage.py seed_data

echo "Starting server..."
exec python manage.py runserver 0.0.0.0:8000
