#!/usr/bin/env python3
"""
Test script for local DB2 container connection and schema initialization
"""
import os
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_db2_connection():
    """Test DB2 connection and basic operations"""
    print("=" * 80)
    print("CEMEX Procurement System - DB2 Local Container Test")
    print("=" * 80)
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    print("\n1. Environment Configuration:")
    print(f"   DB2_HOST: {os.getenv('DB2_HOST', 'Not set')}")
    print(f"   DB2_PORT: {os.getenv('DB2_PORT', 'Not set')}")
    print(f"   DB2_DATABASE: {os.getenv('DB2_DATABASE', 'Not set')}")
    print(f"   DB2_USER: {os.getenv('DB2_USER', 'Not set')}")
    print(f"   DB2_SECURITY: {os.getenv('DB2_SECURITY', 'Not set (no SSL)')}")
    
    # Test ibm_db import
    print("\n2. Testing IBM DB2 Driver Import...")
    try:
        import ibm_db
        print("   ✓ ibm_db imported successfully")
    except ImportError as e:
        print(f"   ✗ Failed to import ibm_db: {e}")
        print("   Run: pip install ibm_db")
        return False
    
    # Test ibm_db_sa import
    print("\n3. Testing IBM DB2 SQLAlchemy Driver Import...")
    try:
        import ibm_db_sa
        print("   ✓ ibm_db_sa imported successfully")
    except ImportError as e:
        print(f"   ✗ Failed to import ibm_db_sa: {e}")
        print("   Run: pip install ibm_db_sa")
        return False
    
    # Test Flask app configuration
    print("\n4. Testing Flask App Configuration...")
    try:
        from app import create_app
        app = create_app()
        print(f"   ✓ Flask app created successfully")
        print(f"   Database URI: {app.config['SQLALCHEMY_DATABASE_URI'][:50]}...")
    except Exception as e:
        print(f"   ✗ Failed to create Flask app: {e}")
        return False
    
    # Test database connection
    print("\n5. Testing Database Connection...")
    try:
        from app.database import db
        with app.app_context():
            # Try to connect
            db.engine.connect()
            print("   ✓ Database connection successful")
    except Exception as e:
        print(f"   ✗ Database connection failed: {e}")
        print("\n   Troubleshooting:")
        print("   - Ensure DB2 container is running: docker ps")
        print("   - Check DB2 logs: docker logs <container_id>")
        print("   - Verify credentials in .env file")
        return False
    
    # Test table creation
    print("\n6. Testing Table Creation...")
    try:
        with app.app_context():
            # Drop all tables first (clean slate)
            print("   Dropping existing tables...")
            db.drop_all()
            
            # Create all tables
            print("   Creating tables from models...")
            db.create_all()
            
            # Verify tables were created
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"   ✓ Created {len(tables)} tables:")
            for table in sorted(tables):
                print(f"      - {table}")
    except Exception as e:
        print(f"   ✗ Table creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test basic CRUD operations
    print("\n7. Testing Basic CRUD Operations...")
    try:
        from app.models.location import Location
        
        with app.app_context():
            # Create
            print("   Creating test location...")
            location = Location(
                name='Test Plant',
                address='Test Address 123',
                city='Test City',
                state='Test State',
                country='Mexico',
                postal_code='12345',
                location_type='Plant'
            )
            db.session.add(location)
            db.session.commit()
            print(f"   ✓ Created location with ID: {location.location_id}")
            
            # Read
            print("   Reading location...")
            found = Location.query.filter_by(name='Test Plant').first()
            if found:
                print(f"   ✓ Found location: {found.name}")
            else:
                print("   ✗ Location not found")
                return False
            
            # Update
            print("   Updating location...")
            found.city = 'Updated City'
            db.session.commit()
            print("   ✓ Location updated")
            
            # Delete
            print("   Deleting location...")
            db.session.delete(found)
            db.session.commit()
            print("   ✓ Location deleted")
            
    except Exception as e:
        print(f"   ✗ CRUD operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 80)
    print("✓ ALL TESTS PASSED - DB2 Local Container is ready!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Run: python load_sample_data.py (to load sample data)")
    print("2. Run: python run.py (to start the Flask application)")
    print("3. Access: http://localhost:5000")
    return True

if __name__ == '__main__':
    success = test_db2_connection()
    sys.exit(0 if success else 1)

# Built by Sabo with the help of Bob 
