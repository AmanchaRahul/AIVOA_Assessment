"""
Database Initialization Script
================================
Creates the PostgreSQL database and tables.

Run this after setting up your .env credentials:
    python init_db.py

What it does:
1. Connects to PostgreSQL using credentials from .env
2. Creates the 'qms_complaints' database if it doesn't exist
3. Creates the 'complaints' table with all required columns
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


def create_database():
    """Create the qms_complaints database if it doesn't exist."""
    db_name = os.getenv('DATABASE_NAME', 'qms_complaints')
    db_user = os.getenv('DATABASE_USER', 'postgres')
    db_password = os.getenv('DATABASE_PASSWORD', 'password')
    db_host = os.getenv('DATABASE_HOST', 'localhost')
    db_port = os.getenv('DATABASE_PORT', '5432')

    print(f"Connecting to PostgreSQL at {db_host}:{db_port} as {db_user}...")
    
    try:
        # Connect to default 'postgres' database to create our database
        conn = psycopg2.connect(
            dbname='postgres',
            user=db_user,
            password=db_password,
            host=db_host,
            port=db_port
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{db_name}'")
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(f'CREATE DATABASE {db_name}')
            print(f"[OK] Database '{db_name}' created successfully!")
        else:
            print(f"[OK] Database '{db_name}' already exists.")

        cursor.close()
        conn.close()

        # Now connect to our database and create tables
        conn = psycopg2.connect(
            dbname=db_name,
            user=db_user,
            password=db_password,
            host=db_host,
            port=db_port
        )
        cursor = conn.cursor()

        # Create the complaints table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS complaints (
                id SERIAL PRIMARY KEY,
                complaint_source VARCHAR(100),
                customer_name VARCHAR(255),
                product_name VARCHAR(255),
                product_strength VARCHAR(100),
                batch_lot_number VARCHAR(100),
                affected_quantity VARCHAR(100),
                manufacturing_date VARCHAR(100),
                expiry_date VARCHAR(100),
                originating_site_block VARCHAR(100),
                impacted_npm VARCHAR(255),
                complaint_category VARCHAR(255),
                complaint_description TEXT,
                structured_defect_summary TEXT,
                severity VARCHAR(50),
                suggested_next_action TEXT,
                initial_risk_assessment TEXT,
                status VARCHAR(50) DEFAULT 'Pending Triage',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE
            )
        ''')
        conn.commit()
        print("[OK] Table 'complaints' created/verified successfully!")

        cursor.close()
        conn.close()
        
        print("\n[SUCCESS] Database initialization complete!")
        print(f"   Database: {db_name}")
        print(f"   Host: {db_host}:{db_port}")
        print(f"   User: {db_user}")

    except psycopg2.OperationalError as e:
        print(f"\n[ERROR] Connection failed: {e}")
        print("\nPlease check your .env file credentials:")
        print(f"   DATABASE_HOST={db_host}")
        print(f"   DATABASE_PORT={db_port}")
        print(f"   DATABASE_USER={db_user}")
        print(f"   DATABASE_NAME={db_name}")
        sys.exit(1)


if __name__ == "__main__":
    create_database()
