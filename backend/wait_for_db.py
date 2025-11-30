#!/usr/bin/env python3
"""
Database connection wait script for Docker containers
Waits for PostgreSQL database to be ready before starting Django
"""

import os
import sys
import time
import psycopg2
import django
from django.core.management import execute_from_command_line

def setup_django():
    """Configure Django settings"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    django.setup()

def wait_for_db():
    """Wait for the database to be ready"""
    print("🔧 Waiting for PostgreSQL database to be ready...")
    
    db_host = os.environ.get('DB_HOST', 'db')
    db_name = os.environ.get('POSTGRES_DB', 'django_db')
    db_user = os.environ.get('POSTGRES_USER', 'django_user')
    db_password = os.environ.get('POSTGRES_PASSWORD', 'django_password')
    
    max_retries = 30
    retry_interval = 2
    
    for attempt in range(max_retries):
        try:
            # Try to connect to PostgreSQL
            conn = psycopg2.connect(
                host=db_host,
                database=db_name,
                user=db_user,
                password=db_password,
                connect_timeout=5
            )
            conn.close()
            print(f"✅ Database is ready! (Attempt {attempt + 1}/{max_retries})")
            return True
        except psycopg2.OperationalError as e:
            print(f"⏳ Database not ready yet... (Attempt {attempt + 1}/{max_retries})")
            print(f"   Error: {e}")
            time.sleep(retry_interval)
    
    print(f"❌ Failed to connect to database after {max_retries} attempts")
    return False

def run_migrations():
    """Run Django migrations"""
    print("🔄 Running Django migrations...")
    try:
        execute_from_command_line(['manage.py', 'migrate'])
        print("✅ Migrations completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

def main():
    """Main startup function"""
    print("🚀 Starting Django backend with database wait...")
    
    # Setup Django first
    setup_django()
    
    # Wait for database
    if not wait_for_db():
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        sys.exit(1)
    
    # Start Django server
    print("🌟 Starting Django development server...")
    execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])

if __name__ == "__main__":
    main()
