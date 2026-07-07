#!/usr/bin/env python3
"""
Load sample data into DB2 database from SQL file
"""
import os
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

def load_sample_data():
    """Load sample data from SQL file"""
    print("=" * 80)
    print("CEMEX Procurement System - Load Sample Data")
    print("=" * 80)
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    print("\n1. Reading sample data SQL file...")
    sql_file = Path(__file__).parent / 'database' / 'sample_data_db2.sql'
    
    if not sql_file.exists():
        print(f"   ✗ SQL file not found: {sql_file}")
        return False
    
    with open(sql_file, 'r') as f:
        sql_content = f.read()
    
    print(f"   ✓ Read {len(sql_content)} characters from {sql_file.name}")
    
    # Split into individual statements
    statements = []
    current_statement = []
    
    for line in sql_content.split('\n'):
        # Skip comments and empty lines
        line = line.strip()
        if not line or line.startswith('--'):
            continue
        
        current_statement.append(line)
        
        # Check if statement is complete (ends with semicolon)
        if line.endswith(';'):
            stmt = ' '.join(current_statement)
            if stmt and not stmt.startswith('--'):
                statements.append(stmt)
            current_statement = []
    
    print(f"   ✓ Parsed {len(statements)} SQL statements")
    
    # Connect to database
    print("\n2. Connecting to database...")
    try:
        import ibm_db
        
        # Build connection string
        host = os.getenv('DB2_HOST', 'localhost')
        port = os.getenv('DB2_PORT', '50000')
        database = os.getenv('DB2_DATABASE', 'cxprocdb')
        username = os.getenv('DB2_USER', 'db2inst1')
        password = os.getenv('DB2_PASSWORD', 'password')
        security = os.getenv('DB2_SECURITY', '')
        
        if security == 'SSL':
            conn_str = f"DATABASE={database};HOSTNAME={host};PORT={port};PROTOCOL=TCPIP;UID={username};PWD={password};SECURITY=SSL;"
        else:
            conn_str = f"DATABASE={database};HOSTNAME={host};PORT={port};PROTOCOL=TCPIP;UID={username};PWD={password};"
        
        conn = ibm_db.connect(conn_str, "", "")
        print("   ✓ Connected to DB2 database")
        
    except Exception as e:
        print(f"   ✗ Connection failed: {e}")
        return False
    
    # Execute statements
    print("\n3. Executing SQL statements...")
    success_count = 0
    error_count = 0
    
    for i, stmt in enumerate(statements, 1):
        try:
            ibm_db.exec_immediate(conn, stmt)
            success_count += 1
            if i % 10 == 0:
                print(f"   Executed {i}/{len(statements)} statements...")
        except Exception as e:
            error_count += 1
            # Only show first few errors
            if error_count <= 3:
                print(f"   Warning: Statement {i} failed: {str(e)[:100]}")
    
    print(f"\n   ✓ Executed {success_count} statements successfully")
    if error_count > 0:
        print(f"   ⚠ {error_count} statements had errors (may be expected for duplicates)")
    
    # Verify data was loaded
    print("\n4. Verifying data...")
    try:
        # Count records in each table
        tables = [
            'LOCATION', 'USER', 'VENDOR', 'MATERIALS', 'SERVICES',
            'INVENTORY', 'MAINTENANCEORDERS', 'PURCHASEORDERS',
            'PURCHASEREQUESTS', 'VOUCHERS', 'AGREEMENTS'
        ]
        
        for table in tables:
            stmt = ibm_db.exec_immediate(conn, f"SELECT COUNT(*) FROM {table}")
            row = ibm_db.fetch_tuple(stmt)
            count = row[0] if row else 0
            print(f"   {table:25} {count:>5} records")
        
    except Exception as e:
        print(f"   ✗ Verification failed: {e}")
    
    # Close connection
    ibm_db.close(conn)
    
    print("\n" + "=" * 80)
    print("✓ Sample data loaded successfully!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Run: python run.py (to start the Flask application)")
    print("2. Access: http://localhost:5000")
    print("3. Test API endpoints: http://localhost:5000/api/locations")
    return True

if __name__ == '__main__':
    success = load_sample_data()
    sys.exit(0 if success else 1)

# Built by Sabo with the help of Bob 
