#!/bin/sh
set -e

echo "🐳 Starting recruitment platform setup..."

# Wait for database to be ready
echo "⏳ Waiting for database..."
while ! nc -z db 3306; do
  sleep 1
done
echo "✅ Database is ready!"

# Make migrations
echo "📦 Making migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations recruitment

# Apply migrations
echo "🔄 Applying migrations..."
python manage.py migrate

# Create HR users
echo "👥 Creating HR users..."
python manage.py create_hr_users

# Collect static files
echo "🎨 Collecting static files..."
python manage.py collectstatic --noinput

# Create media directory if it doesn't exist
mkdir -p /app/media/resumes

echo "🚀 Starting Django server..."
exec "$@"