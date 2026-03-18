#!/bin/bash
set -e

echo "Running migrations..."
python manage.py makemigrations --no-input
python manage.py migrate --no-input

echo "Starting server..."
exec python manage.py runserver 0.0.0.0:8000
